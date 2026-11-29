"""Stop a story book from repeating a story we already published or someone is already making.

Tung, 2026-11-28: the Swedish story "Julmarknaden i Gamla stan" had been published before, and the Finnish
"Ensimmäinen lumi" was the same story as the published "Marraskuun ensilumi" under a new title. The check
then was history.json (a local file only the web app wrote) plus the uploader's exact-title match.

What counts as taken, for one language:
  - every published KieloTV image carousel: its title, English title and the whole story text (its captions),
    read from the Kielo database (read-only, the same login as the carousel uploader: gcloud as an account
    with access to kielo-backend-prod);
  - every claim: a "Story claimed (<lang>): <topic>" line on task T-tung-598 in the kielo-work-assistant repo
    from the last CLAIM_DAYS days. A claim is written and pushed when a story passes the check, so a story
    being made on another machine counts before it is uploaded. Once it is published, the database covers it.

find_clash() asks Gemini whether the new story is the same story as any of them; a first-pass match is only a
candidate, a second, stronger pass must confirm it with a reason (as in kielo-convo-generator's topic_guard.py).
A person who judges a refusal wrong sets STORY_GUARD_ALLOW="<why>": the clash is let through and written to
.story_guard_overrides.jsonl (local, gitignored).

  python story_guard.py fi "Two friends see the first snow in Tampere"      check a topic (database + claims)
  python story_guard.py fi "..." --claim                                     check, and claim it when it is new
  python story_guard.py sv --story archives/sv/<story>                       check a finished story (database only)
  python story_guard.py sv --list                                            print what is taken

Exit codes: 0 new, 1 same as something taken, 2 the check could not run.
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
import time

REPO = os.path.dirname(os.path.abspath(__file__))
WORK_ASSISTANT = os.environ.get("KIELO_WORK_ASSISTANT", os.path.expanduser("~/Desktop/Kielo/kielo-work-assistant"))
CLAIM_TASK = "T-tung-598"
CLAIM_DAYS = 7
CLAIM_RE = re.compile(r"^- (\d{4}-\d{2}-\d{2}): Story claimed \((fi|sv)\): (.+?)\s*$")
PROJECT, SECRET = "kielo-backend-prod", "DATABASE_URL"
SCHEMA = {"fi": "cms_fi", "sv": "cms_sv"}
NAME = {"fi": "Finnish", "sv": "Swedish"}
MODEL = "gemini-2.5-flash"         # first pass over everything taken
CONFIRM_MODEL = "gemini-2.5-pro"   # second pass over the one candidate pair
OVERRIDES = os.path.join(REPO, ".story_guard_overrides.jsonl")


class GuardError(Exception):
    pass


# ------------------------------------------------------------------ what is taken

def published(lang):
    """Every published image carousel in that language: 'Title (English title): story text'."""
    try:
        import certifi
        import psycopg2
    except ImportError as e:
        raise GuardError(f"{e}: run venv/bin/pip install -r requirements.txt")
    try:
        url = subprocess.run(
            ["gcloud", "secrets", "versions", "access", "latest", f"--secret={SECRET}", f"--project={PROJECT}"],
            capture_output=True, text=True, check=True, timeout=60).stdout.strip()
    except (OSError, subprocess.SubprocessError) as e:
        raise GuardError(f"cannot read the database login with gcloud ({e.__class__.__name__}); "
                         "run `gcloud auth login` as an account with access to kielo-backend-prod")
    schema = SCHEMA[lang]
    conn = psycopg2.connect(url, connect_timeout=15, sslrootcert=certifi.where())
    try:
        conn.set_session(readonly=True, autocommit=False)
        cur = conn.cursor()
        cur.execute(f"""
            select v.title, coalesce(v.description, ''), v.created_at::date,
                   (select k.cues from {schema}.kielotv_captions k
                     where k.video_id = v.content_entry_id order by k.content_version_id = v.id desc limit 1)
              from {schema}.content_versions v
             where v.data->>'format_type' = 'image-carousel' and v.is_latest
             order by v.created_at""")
        rows = cur.fetchall()
    finally:
        conn.close()
    out = []
    for title, desc, day, cues in rows:
        text = " ".join(" ".join((c.get("text_primary") or "").split())
                        for c in (cues or []) if isinstance(c, dict) and c.get("slide_index", 1) != 0)
        label = f"{title} ({desc})" if desc and desc != title else title
        out.append(f"{label}, published {day}: {text[:400]}".rstrip(": "))
    return out


def _task_file():
    hits = glob.glob(os.path.join(WORK_ASSISTANT, "tasks", f"{CLAIM_TASK}-*.md"))
    if not hits:
        raise GuardError(f"{CLAIM_TASK} not found under {WORK_ASSISTANT}/tasks (set KIELO_WORK_ASSISTANT)")
    return hits[0]


def _kielo(*args, timeout=180):
    return subprocess.run(["python3", os.path.join(WORK_ASSISTANT, "scripts", "kielo"), *args],
                          cwd=WORK_ASSISTANT, capture_output=True, text=True, timeout=timeout)


def claims(lang, sync=True):
    """Topics claimed in that language in the last CLAIM_DAYS days, newest synced from the team first."""
    if sync:
        r = _kielo("sync", "--quiet")
        if r.returncode != 0:
            print(f"⚠️  story guard: could not sync the work assistant ({(r.stderr or r.stdout).strip()[-200:]}); "
                  "claims from other machines may be missing")
    since = dt.date.today() - dt.timedelta(days=CLAIM_DAYS)
    out = []
    with open(_task_file(), encoding="utf-8") as f:
        for line in f:
            m = CLAIM_RE.match(line)
            if m and m.group(2) == lang and dt.date.fromisoformat(m.group(1)) >= since:
                out.append(f"{m.group(3)}, claimed {m.group(1)} (being made, not published yet)")
    return out


def taken(lang, with_claims=True):
    return published(lang) + (claims(lang) if with_claims else [])


def claim(lang, topic):
    """Record and push that this topic is being made, so other machines see it before it is published."""
    path = _task_file()
    line = f"- {dt.date.today().isoformat()}: Story claimed ({lang}): {' '.join(topic.split())}\n"
    with open(path, encoding="utf-8") as f:
        body = f.read()
    if line in body:
        return True
    with open(path, "a", encoding="utf-8") as f:
        f.write(("" if body.endswith("\n") else "\n") + line)
    r = _kielo("publish", "-m", f"{CLAIM_TASK}: story claimed ({lang})", os.path.relpath(path, WORK_ASSISTANT))
    if r.returncode != 0:
        print(f"⚠️  story guard: claim written to {CLAIM_TASK} but not pushed "
              f"({(r.stderr or r.stdout).strip()[-300:]}); publish it before another machine picks a topic")
        return False
    print(f"📌 story guard: claimed ({lang}) on {CLAIM_TASK}")
    return True


# ------------------------------------------------------------------ the check

RULE = (
    "Same story means the same main event or activity that the whole story is about (two stories about the "
    "first snow, two visits to a Christmas market, two sauna evenings, two first days at a library), even with "
    "different names, city, title or wording. A different event in a similar setting is NOT the same (building "
    "a snowman vs. shovelling snow, buying a Christmas tree vs. a Christmas market), and neither is a different "
    "activity by the same kind of people. A one-page detail (someone drinks glögg) does not make two stories the same."
)


def _ask(client, model, prompt):
    from google.genai import types
    r = client.models.generate_content(
        model=model, contents=[prompt],
        config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0))
    return json.loads(r.text)


def _client():
    from dotenv import load_dotenv
    load_dotenv(os.path.join(REPO, ".env"))
    os.environ.setdefault("GOOGLE_GENAI_API_VERSION", "v1beta")  # JSON mode needs v1beta (google-genai >= 3)
    from google import genai  # reads GOOGLE_API_KEY (this repo's .env name) or GEMINI_API_KEY
    return genai.Client()


def _record_override(new_text, lang, past, reason, why):
    entry = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "language": lang, "new": new_text,
             "past": past, "guard_reason": reason, "allowed_because": why}
    with open(OVERRIDES, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def find_clash(new_text, lang, entries, client=None):
    """Return the taken entry that is the same story as new_text, or None. Raises GuardError if it cannot check."""
    if not entries or not new_text:
        return None
    client = client or _client()
    name = NAME[lang]
    try:
        first = _ask(client, MODEL, (
            f"A language-learning app publishes short illustrated {name} picture-book stories. Is the NEW story the "
            f"same story as any TAKEN one? {RULE}\n\nNEW: {new_text}\n\nTAKEN:\n"
            + "\n".join(f"{i + 1}. {e}" for i, e in enumerate(entries))
            + '\n\nAnswer JSON: {"same": true|false, "number": <the matching TAKEN number, or 0>}'))
        if not first.get("same"):
            return None
        n = int(first.get("number") or 0)
        match = entries[n - 1] if 1 <= n <= len(entries) else None
        if not match:
            return None
        second = _ask(client, CONFIRM_MODEL, (
            f"A language-learning app publishes short illustrated {name} picture-book stories. Compare one NEW story "
            f"with one TAKEN story. {RULE} If it could be either, answer false: a wrong refusal costs more than a "
            f"near repeat.\n\nNEW: {new_text}\nTAKEN: {match}\n\n"
            'Answer JSON: {"same": true|false, "reason": "<one short sentence: what each story is about>"}'))
    except Exception as e:
        raise GuardError(f"Gemini check failed ({e})")
    reason = (second.get("reason") or "").strip()
    short = match.split(": ", 1)[0]
    if not second.get("same"):
        print(f"🧭 story guard: first pass matched '{short}', second pass says different ({reason})")
        return None
    print(f"🧭 story guard: same as '{short}': {reason}")
    why = os.environ.get("STORY_GUARD_ALLOW", "").strip()
    if why:
        _record_override(new_text, lang, match, reason, why)
        print(f"✋ story guard: allowed anyway (STORY_GUARD_ALLOW: {why}); recorded in {os.path.basename(OVERRIDES)}")
        return None
    return short


def story_text(story_dir_or_data):
    """'Title (English title): page texts' from a story folder or a story dict."""
    s = story_dir_or_data
    if isinstance(s, str):
        with open(os.path.join(s, "data", "story.json"), encoding="utf-8") as f:
            s = json.load(f)
    lang = s.get("language") or ("sv" if "title_sv" in s else "fi")
    texts = " ".join(" ".join((p.get(f"text_{lang}") or "").split())
                     for p in s.get("pages", []) if p.get("type") != "cover" and p.get("page_number", 2) != 1)
    title = s.get(f"title_{lang}") or ""
    return lang, f"{title} ({s.get('title_en', '')}): {texts}"


def check(lang, text, with_claims=True):
    """(clash or None). Raises GuardError when the check cannot run."""
    entries = taken(lang, with_claims=with_claims)
    print(f"🧭 story guard: {len(entries)} taken {NAME[lang]} stories")
    return find_clash(text, lang, entries)


def main():
    ap = argparse.ArgumentParser(description="Stop a story book from repeating a published or claimed story.")
    ap.add_argument("lang", choices=sorted(SCHEMA))
    ap.add_argument("topic", nargs="*", help="the topic (and setting) the story will be about")
    ap.add_argument("--story", help="check a finished story folder instead (published stories only)")
    ap.add_argument("--claim", action="store_true", help="when the topic is new, claim it on " + CLAIM_TASK)
    ap.add_argument("--list", action="store_true", help="print everything taken and stop")
    a = ap.parse_args()
    try:
        if a.list:
            for e in taken(a.lang):
                print("-", e)
            return 0
        if a.story:
            lang, text = story_text(a.story)
            if lang != a.lang:
                ap.error(f"{a.story} is a {lang} story")
            clash = check(a.lang, text, with_claims=False)
        else:
            text = " ".join(a.topic).strip()
            if not text:
                ap.error("give a topic, --story DIR or --list")
            clash = check(a.lang, text)
            if not clash and a.claim:
                claim(a.lang, text)
    except GuardError as e:
        print(f"⚠️  story guard: {e}")
        return 2
    print(f"❌ same as: {clash}" if clash else "✅ new story")
    return 1 if clash else 0


if __name__ == "__main__":
    sys.exit(main())
