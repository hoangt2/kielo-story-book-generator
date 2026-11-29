# Prompts for the Story Book Generator (Finnish and Swedish)
import random

from cinematography import CAMERA_STYLE_GUIDE, build_shot_plan, format_shot_plan
from languages import LANGUAGES, SV_LEVEL_CONSTRAINTS, SV_STORY_THEMES, normalize_language

# Theme categories for UI selection
THEME_CATEGORIES = {
    "random": "🎲 Random (Any Theme)",
    "winter": "❄️ Winter",
    "spring": "🌸 Spring", 
    "summer": "☀️ Summer",
    "autumn": "🍂 Autumn",
    "everyday": "🏠 Everyday Life",
    "special": "✨ Special Occasions",
}

# Diverse story themes with categories
STORY_THEMES = [
    # Winter themes
    {"category": "winter", "season": "Winter", "setting": "a ski resort in Lapland", "activity": "learning to ski or snowboard", "mood": "adventurous"},
    {"category": "winter", "season": "Winter", "setting": "a cozy cabin (mökki) by a frozen lake", "activity": "ice fishing and making hot cocoa", "mood": "peaceful"},
    {"category": "winter", "season": "Winter", "setting": "Helsinki during Christmas markets", "activity": "shopping for gifts and drinking glögi", "mood": "festive"},
    {"category": "winter", "season": "Winter", "setting": "a school during winter break", "activity": "building a snow fort or ice skating", "mood": "playful"},
    {"category": "winter", "season": "Winter", "setting": "the Northern Lights viewing area in Rovaniemi", "activity": "waiting to see aurora borealis", "mood": "magical"},
    {"category": "winter", "season": "Winter", "setting": "a Finnish home on Independence Day (December 6th)", "activity": "lighting candles and watching the presidential ball on TV", "mood": "patriotic"},
    {"category": "winter", "season": "Winter", "setting": "a cross-country ski trail in a snowy forest", "activity": "skiing with friends or family", "mood": "invigorating"},
    {"category": "winter", "season": "Winter", "setting": "a cozy library during a snowstorm", "activity": "reading books and drinking tea", "mood": "cozy"},
    
    # Spring themes
    {"category": "spring", "season": "Spring", "setting": "a park during Vappu (May Day) celebration", "activity": "having a picnic and watching students celebrate", "mood": "joyful"},
    {"category": "spring", "season": "Spring", "setting": "a Finnish school", "activity": "preparing for graduation or exams", "mood": "hopeful"},
    {"category": "spring", "season": "Spring", "setting": "a garden or allotment", "activity": "planting vegetables and flowers", "mood": "refreshing"},
    {"category": "spring", "season": "Spring", "setting": "a nature trail in a national park", "activity": "bird watching as birds return from migration", "mood": "curious"},
    {"category": "spring", "season": "Spring", "setting": "a Finnish town during Easter", "activity": "children dressed as witches going door-to-door (virpominen)", "mood": "playful"},
    {"category": "spring", "season": "Spring", "setting": "a lakeside during ice melting season", "activity": "watching ice break up and birds return", "mood": "hopeful"},
    {"category": "spring", "season": "Spring", "setting": "a city during spring cleaning", "activity": "cleaning and organizing the home", "mood": "productive"},
    
    # Summer themes
    {"category": "summer", "season": "Summer", "setting": "a summer cottage (kesämökki)", "activity": "swimming, sauna, and grilling makkara", "mood": "relaxing"},
    {"category": "summer", "season": "Summer", "setting": "a music festival like Ruisrock or Flow", "activity": "enjoying live music and meeting new friends", "mood": "exciting"},
    {"category": "summer", "season": "Summer", "setting": "an island in the Finnish archipelago", "activity": "kayaking and exploring nature", "mood": "adventurous"},
    {"category": "summer", "season": "Summer", "setting": "a Finnish baseball (pesäpallo) game", "activity": "cheering for the local team", "mood": "energetic"},
    {"category": "summer", "season": "Summer", "setting": "midnight sun in Lapland", "activity": "hiking at midnight when the sun doesn't set", "mood": "surreal"},
    {"category": "summer", "season": "Summer", "setting": "a Midsummer (Juhannus) celebration", "activity": "dancing around the bonfire and enjoying sauna", "mood": "festive"},
    {"category": "summer", "season": "Summer", "setting": "a Finnish beach (uimaranta)", "activity": "swimming and having a picnic", "mood": "carefree"},
    {"category": "summer", "season": "Summer", "setting": "a forest looking for berries", "activity": "picking wild blueberries or lingonberries", "mood": "peaceful"},
    {"category": "summer", "season": "Summer", "setting": "a harbor watching boats", "activity": "learning about sailing or fishing", "mood": "curious"},
    
    # Autumn themes  
    {"category": "autumn", "season": "Autumn", "setting": "a forest during ruska (fall foliage)", "activity": "picking mushrooms and berries", "mood": "peaceful"},
    {"category": "autumn", "season": "Autumn", "setting": "a library or bookstore", "activity": "discovering a new favorite book", "mood": "cozy"},
    {"category": "autumn", "season": "Autumn", "setting": "a Finnish school on the first day", "activity": "meeting new classmates", "mood": "nervous but exciting"},
    {"category": "autumn", "season": "Autumn", "setting": "a farm during harvest time", "activity": "helping with apple picking", "mood": "hardworking"},
    {"category": "autumn", "season": "Autumn", "setting": "a café during a rainy day", "activity": "drinking coffee and people-watching", "mood": "reflective"},
    {"category": "autumn", "season": "Autumn", "setting": "a Halloween party in Finland", "activity": "carving pumpkins and wearing costumes", "mood": "spooky fun"},
    {"category": "autumn", "season": "Autumn", "setting": "a nature reserve during bird migration", "activity": "watching cranes fly south", "mood": "contemplative"},
    {"category": "autumn", "season": "Autumn", "setting": "a Finnish home preparing for winter", "activity": "putting up winter tires or storing summer things", "mood": "practical"},
    
    # Everyday life themes
    {"category": "everyday", "season": "any season", "setting": "a Finnish sauna", "activity": "experiencing traditional sauna rituals", "mood": "relaxing"},
    {"category": "everyday", "season": "any season", "setting": "a hospital or clinic", "activity": "visiting a doctor or visiting a friend", "mood": "caring"},
    {"category": "everyday", "season": "any season", "setting": "a train traveling across Finland (VR)", "activity": "a journey from south to north", "mood": "contemplative"},
    {"category": "everyday", "season": "any season", "setting": "a workplace or office", "activity": "the first day at a new job", "mood": "nervous"},
    {"category": "everyday", "season": "any season", "setting": "a Finnish home kitchen", "activity": "cooking a traditional Finnish meal together", "mood": "warm"},
    {"category": "everyday", "season": "any season", "setting": "a museum like Ateneum or Kiasma", "activity": "learning about Finnish art", "mood": "curious"},
    {"category": "everyday", "season": "any season", "setting": "a supermarket (K-Market or S-Market)", "activity": "doing weekly grocery shopping", "mood": "everyday"},
    {"category": "everyday", "season": "any season", "setting": "a gym or sports center", "activity": "trying a new sport or exercise class", "mood": "energetic"},
    {"category": "everyday", "season": "any season", "setting": "a public swimming hall (uimahalli)", "activity": "swimming laps and relaxing in the sauna", "mood": "refreshing"},
    {"category": "everyday", "season": "any season", "setting": "an apartment building (kerrostalo)", "activity": "meeting neighbors or dealing with a maintenance issue", "mood": "community"},
    {"category": "everyday", "season": "any season", "setting": "a Finnish bus or tram", "activity": "commuting to work or school", "mood": "routine"},
    {"category": "everyday", "season": "any season", "setting": "a post office or package pickup point", "activity": "sending or receiving a package", "mood": "practical"},
    {"category": "everyday", "season": "any season", "setting": "a Finnish bank or KELA office", "activity": "handling paperwork or asking for help", "mood": "bureaucratic"},
    {"category": "everyday", "season": "any season", "setting": "a hairdresser or barber shop", "activity": "getting a new haircut", "mood": "social"},
    
    # Special occasions and character-focused themes
    {"category": "special", "season": "any season", "setting": "anywhere in Finland", "activity": "an immigrant's first winter in Finland", "mood": "cultural discovery"},
    {"category": "special", "season": "any season", "setting": "a retirement home or elderly person's house", "activity": "a grandchild visiting grandparents", "mood": "intergenerational"},
    {"category": "special", "season": "any season", "setting": "a pet store or animal shelter", "activity": "adopting a pet", "mood": "heartwarming"},
    {"category": "special", "season": "any season", "setting": "a Finnish-Swedish bilingual area like Vaasa", "activity": "navigating two languages", "mood": "educational"},
    {"category": "special", "season": "any season", "setting": "a wedding venue", "activity": "attending a Finnish wedding", "mood": "celebratory"},
    {"category": "special", "season": "any season", "setting": "a Finnish church or cemetery (hautausmaa)", "activity": "remembering loved ones on All Saints' Day", "mood": "thoughtful"},
    {"category": "special", "season": "any season", "setting": "a children's birthday party", "activity": "celebrating with games and cake", "mood": "joyful"},
    {"category": "special", "season": "any season", "setting": "a driving school", "activity": "learning to drive in Finnish conditions", "mood": "challenging"},
    {"category": "special", "season": "any season", "setting": "a Finnish language course classroom", "activity": "learning Finnish with classmates from around the world", "mood": "educational"},
    {"category": "special", "season": "any season", "setting": "an escape room or game café", "activity": "solving puzzles with friends", "mood": "fun"},
]

def get_theme_categories():
    """Returns available theme categories for the UI dropdown."""
    return THEME_CATEGORIES

THEMES_BY_LANGUAGE = {
    "fi": STORY_THEMES,
    "sv": SV_STORY_THEMES,
}

def get_themes_by_category(category=None, language="fi"):
    """Returns themes filtered by category. If None or 'random', returns all themes."""
    themes = THEMES_BY_LANGUAGE[normalize_language(language)]
    if category is None or category == "random":
        return themes
    return [t for t in themes if t["category"] == category]

def select_theme(category=None, used_themes=None, language="fi"):
    """
    Selects a random theme from the specified category, avoiding recently used themes.

    Args:
        category: Theme category (e.g., 'winter', 'summer') or None/'random' for any
        used_themes: List of recently used theme settings to avoid
        language: Language code ('fi' or 'sv'), which picks the theme list
    """
    available_themes = get_themes_by_category(category, language)
    
    # Filter out recently used themes if provided
    if used_themes:
        # Create a set of (setting, activity) tuples that were recently used
        used_set = {(t.get("setting"), t.get("activity")) for t in used_themes}
        filtered = [t for t in available_themes if (t["setting"], t["activity"]) not in used_set]
        
        # If we've used all themes in this category, just use all available
        if filtered:
            available_themes = filtered
    
    return random.choice(available_themes)


# CEFR writing constraints per level, shared with the topic suggester.
LEVEL_CONSTRAINTS = {
    "A1": """
**Constraints:**
1.  **Level:** A1 (Breakthrough).
2.  **Sentence Structure:** Very simple Subject-Verb or Subject-Verb-Object only. One clause per sentence.
3.  **Verb Forms:** Present tense only (minä olen, hän menee). Only 1st and 3rd person singular.
4.  **Cases:** Nominative and basic Partitive only. No complex case endings.
5.  **Vocabulary:** Most basic everyday words only (max 200-300 most common Finnish words). Greetings, numbers, colors, family, food.
6.  **Sentence Length:** 3-6 words per sentence maximum.
7.  **Grammar:** No negation chains. Simple "ei" negation only. No possessive suffixes.
""",
    "A2": """
**Constraints:**
1.  **Level:** A2 (Elementary).
2.  **Sentence Structure:** Simple Subject-Verb-Object (SVO). Avoid complex inversions. Occasional "ja" (and) conjunctions.
3.  **Verb Forms:** Present (minä asun) and simple past (hän käveli). Minimize perfect tenses/passive.
4.  **Cases:** Nominative, Partitive, Illative, Inessive. Avoid complex cases.
5.  **Vocabulary:** Common, everyday words (max 500 most common Finnish words). Daily routines, shopping, weather.
6.  **Sentence Length:** 5-10 words per sentence maximum.
7.  **Grammar:** Simple negation. Basic postpositions. No complex verb chains.
""",
    "B1": """
**Constraints:**
1.  **Level:** B1 (Intermediate).
2.  **Sentence Structure:** Mix of simple and compound sentences. Basic subordinate clauses with "koska" (because), "kun" (when).
3.  **Verb Forms:** Present, past, and perfect tenses. Introduce conditional mood (haluaisin). Some passive voice.
4.  **Cases:** All basic cases including Elative, Adessive, Ablative, Allative. Introduce Essive occasionally.
5.  **Vocabulary:** Broader vocabulary including common abstract concepts. Opinions, emotions, plans.
6.  **Sentence Length:** 8-12 words per sentence.
7.  **Grammar:** Comparative adjectives. Basic relative clauses. Simple infinitive constructions.
""",
    "B2": """
**Constraints:**
1.  **Level:** B2 (Upper Intermediate).
2.  **Sentence Structure:** Compound and complex sentences. Multiple subordinate clauses. Relative clauses with "joka".
3.  **Verb Forms:** All common tenses and moods. Conditional and passive used naturally. Perfect and pluperfect tenses.
4.  **Cases:** All common cases used naturally including Essive and Translative.
5.  **Vocabulary:** Rich vocabulary including abstract concepts, less common words, and some idiomatic expressions.
6.  **Sentence Length:** 10-15 words per sentence.
7.  **Grammar:** Participial constructions. Complex verb chains. Possessive suffixes.
""",
    "C1": """
**Constraints:**
1.  **Level:** C1 (Advanced).
2.  **Sentence Structure:** Complex sentences with multiple clauses, inversions, and varied structures. Natural Finnish word order.
3.  **Verb Forms:** All tenses and moods including potential mood. Passive voice used frequently and naturally.
4.  **Cases:** All 15 cases used naturally, including Comitative and Instructive where appropriate.
5.  **Vocabulary:** Rich, nuanced vocabulary. Some idioms, colloquialisms, and varied register.
6.  **Sentence Length:** 10-18 words per sentence. Varied for rhythm.
7.  **Grammar:** Agent participles. Temporal constructions. Nuanced modal expressions.
""",
    "C2": """
**Constraints:**
1.  **Level:** C2 (Mastery).
2.  **Sentence Structure:** Fully natural Finnish prose. Complex nested clauses, literary devices, and stylistic variation.
3.  **Verb Forms:** All tenses, moods, and voices used masterfully. Archaic or literary forms where stylistically appropriate.
4.  **Cases:** All 15 cases deployed with native-like precision and frequency.
5.  **Vocabulary:** Extensive vocabulary including literary expressions, proverbs, wordplay, and register-appropriate language.
6.  **Sentence Length:** 12-25 words per sentence. Varied and rhythmic.
7.  **Grammar:** Full command of Finnish grammar. Rare constructions, emphasis particles, and discourse markers used naturally.
"""
}


# "Simple" stories: one short sentence per page, very common words only.
# Modelled on the early Kielo book that went viral ("Liisa ja Antti ovat Turussa." /
# "Liisa and Antti are in Turku." on one page). Tung, 2026-11-16.
SIMPLE_PAGE_RULES = """
**SUPER SIMPLE STORY (overrides the length rules above):**
- Every page, the cover excepted, has EXACTLY ONE sentence: 3-6 words, one clause, no commas, ends with "." "!" or "?".
- Use only the ~100 most common words of the language, plus the characters' names and at most one real place name
  (optional; see the opening rule: never as the first story page).
  Prefer: to be, to have, to go, to come, to see, to eat, to drink, to buy, to like, to want, to sit, to walk,
  colours, numbers, food, weather, family, home, shop, café, park, sea, boat, dog, cat, big, small, good, cold, warm.
- At most ONE new word per page that a total beginner may not know; reuse words from earlier pages on purpose
  (repetition is how the learner learns: "Liisa ja Antti ovat kahvilassa." ... "Liisa ja Antti ovat puistossa.").
- Present tense, third person, statements and an occasional simple question. No negation chains, no subordinate clauses.
- The pictures carry the story; the sentence names what the picture shows. The story still has a start, a small
  surprise or joke, and an ending.
- `text_en` is a plain, close translation of the one sentence (same meaning, natural English).
- The title is 1-3 words.
"""


def get_story_prompt(level="A1", previous_stories=None, theme_category=None, used_themes=None, custom_topic=None, page_count=10, custom_setting=None, grammar_feedback=None, language="fi", simple=False):
    """
    Generate a story prompt based on the difficulty level, history, and theme.

    Args:
        level: "A1", "A2", "B1", "B2", "C1", or "C2"
        previous_stories: List of dicts containing info about past stories.
        theme_category: Optional category to constrain theme selection
        used_themes: List of recently used themes to avoid
        grammar_feedback: Feedback from a previous failed grammar check to avoid the same mistakes
        language: "fi" or "sv"
    """
    language = normalize_language(language)
    L = LANGUAGES[language]
    tk = f"title_{language}"
    xk = f"text_{language}"
    # Swedish has its own constraints (no cases); Finnish keeps the originals.
    if language == "sv":
        constraints = SV_LEVEL_CONSTRAINTS.get(level, SV_LEVEL_CONSTRAINTS["A1"])
    else:
        constraints = LEVEL_CONSTRAINTS.get(level, LEVEL_CONSTRAINTS["A1"])
    if simple:
        constraints += SIMPLE_PAGE_RULES
    
    # Build history context
    history_context = ""
    if previous_stories:
        history_list = "\n".join([f"- {s.get('title_en')} (Characters: {', '.join(s.get('characters', []))})" for s in previous_stories])
        history_context = f"""
**AVOID REPETITION:**
The following stories have already been generated. DO NOT repeat these exact plots, titles, or character combinations.
{history_list}
"""
    
    
    # Select a theme for this story (respecting category and avoiding used themes)
    if custom_topic:
        theme_instruction = f"""
**MANDATORY CUSTOM TOPIC (You MUST follow this):**
The user has requested a story about: **{custom_topic}**

- **Topic:** {custom_topic}
- **Season & Setting:** Choose an appropriate season and valid {L['adjective']} setting for this topic. {'(Use the user-provided setting below)' if custom_setting else '(Choose a diverse setting)'}
- **Mood:** Choose a mood that matches the topic.

**CREATIVITY GUIDELINES:**
- The story must center around the requested topic.
- The story is about daily situations, not a fairy tale (unless the topic implies otherwise, but try to keep it grounded in reality/authentic {L['adjective']} culture).
- The story should be engaging and interesting.
- Add some humor to the story when appropriate.
- Create diverse characters: Different ages, backgrounds, professions, include foreigners/immigrants when fitting.
- There can be animals in the story to make it more interesting.
- Make the ending satisfying and memorable.
"""
    else:
        theme = select_theme(category=theme_category, used_themes=used_themes, language=language)
        theme_instruction = f"""
**MANDATORY THEME (You MUST follow this):**
- **Season:** {theme['season']}
- **Setting:** {theme['setting']}
- **Main Activity:** {theme['activity']}
- **Mood/Tone:** {theme['mood']}

**CREATIVITY GUIDELINES:**
- {L['cliche']}
- The story is about daily situations, not a fairy tale
- The story should be engaging and interesting, incorporating authentic {L['adjective']} culture
- Add some humor to the story when appropriate
- Create diverse characters: Different ages, backgrounds, professions, include foreigners/immigrants when fitting
- There can be animals in the story to make it more interesting
- Make the ending satisfying and memorable
"""

    
    # Setting instruction
    setting_instruction = "7.  **Setting:** "
    if custom_setting:
        setting_instruction += f"{custom_setting}. (You MUST use this specific setting!)"
    else:
        setting_instruction += "A REAL, specific location in {L['country']} (e.g., {L['location_examples']}, at home, at school, at work, etc.). AVOID repetitive famous tourist spots (like {L['tourist_spot']}) unless specifically requested. Use diverse settings: libraries, parks, suburbs, small towns, nature trails, etc."
    # Tung, 2026-11-28: "why most story start with someone is at some real place ... okay to mention the
    # location but not like all the time at the opening". 18 of 41 Finnish and 17 of 24 Swedish published
    # stories named a city in their first two sentences.
    setting_instruction += (
        "\n    The setting is for the pictures; the TEXT does not have to name it. **Opening:** the first story page "
        "starts with a small moment: what someone does, sees, hears or wants (\"Maya hears a knock.\", \"The oven "
        "is warm.\"). Do NOT open with where the characters are or a city/date line (\"X and Y are in <city>.\", "
        "\"It is evening in <city>.\", \"X lives in <city>.\"). Name a city or region at most once in the whole "
        "story, only where it adds something, and in most stories not at all.")

    # One camera framing per page, so the illustrations do not all end up as the
    # same straight-on mid shot (see cinematography.py).
    shot_plan_instruction = format_shot_plan(build_shot_plan(page_count))

    return f"""
You are a {L['adjective']} language learning content creator. Your goal is to generate an engaging and UNIQUE story for {level} level learners.

{history_context}

{theme_instruction}

{constraints}
{setting_instruction}
8.  **Length:** EXACTLY {page_count} pages (plus cover).
9.  **Format:** Return ONLY a valid JSON object.
{f'''
**⚠️ CRITICAL: PREVIOUS GRAMMAR ERRORS — DO NOT REPEAT THESE MISTAKES:**
A previous version of this story was rejected for the following grammar issues. You MUST avoid these exact errors in your new version:
{grammar_feedback}

Pay extra attention to:
{L["grammar_reminders"]}
''' if grammar_feedback else ''}

**CRITICAL INSTRUCTION: VISUAL CONSISTENCY**
- **Randomly decide** to have 1, 2, or 3 main characters for the story.
- You MUST define ALL main characters in the `characters` list.
- **IMPORTANT**: In every `image_description`, you MUST repeat the **FULL VISUAL DESCRIPTION** of ALL characters present in the scene. Do NOT just use their names.
    - BAD: "Sofia is smiling."
    - GOOD: "Sofia, a young girl with curly blonde hair wearing a blue dress, is smiling."
- Each character `description` names a clear skin colour (for example "light skin with a warm peach tone") and, if the story goes outdoors, the character's outdoor clothes (coat, scarf, hat) — these stay the same on every page.

**CRITICAL INSTRUCTION: EVERY PICTURE MUST MAKE SENSE FOR THE STORY**
Each picture is drawn on its own, from its `image_description` alone, so the description must carry the story logic:
- **Who is there:** name everyone visible. When the text implies a group (a choir, a class, colleagues, a team, a café full of people), show the group as background people, e.g. "about ten other adults of mixed ages, clearly different people from <main characters>". A main character who is alone on the page is described as alone, and the description says who is NOT in the picture (e.g. "Erik is NOT in this picture").
- **Who is not there yet:** a character appears only from the page where the text brings them in. Someone who has not met the hero yet is not walking beside them.
- **Same place, same words:** give each place one short fixed description (e.g. "a bright parish hall with a high wooden-beamed ceiling, tall arched windows and an upright piano") and repeat it word for word on every page set there.
- **The page's action:** the picture shows what that page's sentences say happens — not a later or earlier step, and not just a face when the text says "the pies go into the oven".
- **Same clothes:** repeat each character's clothes, including outdoor clothes, on every page they appear.
- **Local customs:** in a Finnish or Swedish home, people wear socks or slippers, never outdoor shoes.

**CRITICAL INSTRUCTION: NARRATIVE PERSPECTIVE CONSISTENCY**
- Choose ONE narrative perspective for the entire story and keep it consistent on EVERY page.
- If the story uses 3rd person ({L['perspective_3rd']}), ALL pages must use 3rd person.
- If the story uses 1st person ({L['perspective_1st']}), ALL pages must use 1st person.
- NEVER switch perspective mid-story. The camera shot type (e.g. FIRST-PERSON POV) describes only the ILLUSTRATION angle — it must NOT change the grammatical person of the {L['adjective']} text.

{shot_plan_instruction}

**TITLE GUIDELINES:**
- Do NOT use "[Activity] in [Place]" format (e.g., avoid "Ice Cream Summer in Tampere", "Swimming in Helsinki").
- Do NOT use overly dramatic or mysterious titles (e.g., avoid "The Sweet Mystery", "The Secret Recipe", "The Hidden Truth").
- Instead, use NATURAL, straightforward titles that describe what the story is about.
- Good examples: {L['title_examples']}.
- The title should feel natural and fitting — like the name of a short story, not a thriller or a fairy tale.

**JSON Structure:**
{{
  "{tk}": "Natural {L['adjective']} Title",
  "title_en": "Natural English Title",
  "characters": [
    {{
      "name": "Name",
      "description": "Detailed visual description (hair, skin, clothes, accessories)."
    }}
  ],
  "pages": [
    {{
      "page_number": 1,
      "type": "cover",
      "{xk}": "Title of the story",
      "text_en": "Title of the story",
      "image_description": "HERO POSTER SHOT: a dynamic, mid-action scene that teases the story. Show characters DOING something (not standing still). The subject of the title (object, animal, place, etc.) MUST be prominently visible — if the title is 'The Blue Backpack', the blue backpack must be large and obvious. INCLUDE FULL CHARACTER DETAILS."
    }},
    {{
      "page_number": 2,
      "type": "story",
      "{xk}": "{L['adjective']} text...",
      "text_en": "English translation...",
      "image_description": "<THIS PAGE'S ASSIGNED SHOT NAME>: visual description written so the camera angle, height and distance are unmistakable. REMEMBER TO DESCRIBE CHARACTERS FULLY."
    }},
    {{
      "page_number": 3,
      "type": "story",
      "{xk}": "{L['adjective']} text...",
      "text_en": "English translation...",
      "image_description": "<THIS PAGE'S ASSIGNED SHOT NAME>: visual description..."
    }},
    {{
      "page_number": 4,
      "type": "story",
      "{xk}": "{L['adjective']} text...",
      "text_en": "English translation...",
      "image_description": "<THIS PAGE'S ASSIGNED SHOT NAME>: visual description..."
    }},
    {{
      "page_number": 5,
      "type": "story",
      "{xk}": "{L['adjective']} text...",
      "text_en": "English translation...",
      "image_description": "<THIS PAGE'S ASSIGNED SHOT NAME>: visual description..."
    }},
    {{
      "page_number": 6,
      "type": "story",
      "{xk}": "{L['adjective']} text...",
      "text_en": "English translation...",
      "image_description": "<THIS PAGE'S ASSIGNED SHOT NAME>: visual description..."
    }},
    {{
      "page_number": 7,
      "type": "story",
      "{xk}": "{L['adjective']} text...",
      "text_en": "English translation...",
      "image_description": "<THIS PAGE'S ASSIGNED SHOT NAME>: visual description..."
    }}
  ]
}}
"""

IMAGE_STYLE_GUIDE = """
Illustration style: A playful, modern minimalist doodle-style 2D illustration. 
The illustration must feature bold, thick, uniform black outlines with flat, naturalistic colors.
Do not use gradients, 3D rendering, or complex shading. Characters should have friendly, exaggerated proportions with simple, clean features. 
High quality vector-art style.

IMPORTANT: Do NOT include any text, words, letters, or numbers in the image. The image should be purely visual.
""" + CAMERA_STYLE_GUIDE
