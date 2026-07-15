import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

ARCHETYPES = {
    ("polyglot", "documentation_nerd"): {
        "name": "The Chaotic Librarian",
        "emoji": "📚🌀",
        "tagline": "Writes docs for code nobody asked for, in 10 languages."
    },
    ("polyglot", "ships_first_documents_never"): {
        "name": "The Feral Polyglot",
        "emoji": "🌶️💀",
        "tagline": "10 languages. Zero READMEs. Absolute menace."
    },
    ("language_loyalist", "documentation_nerd"): {
        "name": "The Zen Monk",
        "emoji": "🧘‍♀️",
        "tagline": "One language. Perfect docs. Judges everyone else silently."
    },
    ("language_loyalist", "ships_first_documents_never"): {
        "name": "The Cave Dweller",
        "emoji": "🦇",
        "tagline": "Python only. No docs. The code IS the documentation."
    },
    ("polyglot", "big_learner_not_builder_yet"): {
        "name": "The Eternal Student",
        "emoji": "📖✨",
        "tagline": "Forked everything. Built nothing. Knows everything theoretically."
    },
    ("original_builder", "documentation_nerd"): {
        "name": "The Architect",
        "emoji": "🏗️",
        "tagline": "Original repos. Clean docs. Probably has opinions about folder structure."
    },
}

def _pick_archetype(signals):
    for combo, archetype in ARCHETYPES.items():
        if all(s in signals for s in combo):
            return archetype
    # default fallback
    return {
        "name": "The Wild Card",
        "emoji": "🃏",
        "tagline": "Defies classification. The analyzer gave up."
    }

def generate_roast(analysis, mode="balanced"):
    """
    mode: 'brutal' | 'hype' | 'balanced'
    """
    identity = analysis.get("identity", {})
    lang_profile = analysis.get("language_profile", {})
    project_profile = analysis.get("project_profile", {})
    signals = analysis.get("personality_signals", [])
    readme_score = analysis.get("readme_score", 0)
    archetype = _pick_archetype(signals)

    mode_instructions = {
        "brutal": "Be brutally honest and savage. Roast them like a senior dev who has seen it all. Still constructive but don't hold back.",
        "hype": "Be their biggest hype person. Celebrate everything. Spin every weakness into a strength. Pure serotonin.",
        "balanced": "Mix roast with genuine insight. Be funny but fair. Like a senior dev who actually likes them but won't coddle them.",
    }
    archetype_name = archetype['name']
    archetype_emoji = archetype['emoji']

    prompt = f"""You are VibeCheck — an AI that analyzes GitHub profiles and gives brutally honest, funny, GenZ-coded developer personality readings.

Here is the data for GitHub user @{identity.get('username')}:

NAME: {identity.get('name')}
ACCOUNT AGE: {identity.get('account_age_years')} years
FOLLOWERS: {identity.get('followers')} | FOLLOWING: {identity.get('following')}
BIO: {identity.get('bio') or 'No bio. The mystery deepens.'}

LANGUAGES: {json.dumps(lang_profile.get('breakdown', {}))}
TOP LANGUAGE: {lang_profile.get('top_language')}
LANGUAGE DIVERSITY: {lang_profile.get('diversity_score')} languages

REPOS: {project_profile.get('total_repos')} total | {project_profile.get('original_repos')} original | {project_profile.get('forked_repos')} forked
TOTAL STARS: {project_profile.get('total_stars')}
README SCORE: {readme_score}/100
FOCUS AREAS: {project_profile.get('focus_area')}
PERSONALITY SIGNALS: {signals}

ASSIGNED ARCHETYPE: {archetype['name']} {archetype['emoji']}

TONE: {mode_instructions.get(mode)}

CRITICAL RULES:
- The archetype is LOCKED as "{archetype_name}" — do NOT change it
- Base the roast on the ACTUAL numbers provided, not assumptions
- README score is {readme_score}/100 — if above 70, they ARE a documentation person
- Do not mention zero repos or zero followers if the data shows otherwise

Generate a VibeCheck report with EXACTLY this structure (respond in JSON only, no markdown backticks):
{{
  "archetype": "{archetype_name}",
  "archetype_emoji": "{archetype_emoji}",
  "tagline": "a punchy one-liner about this dev",
  "roast": "2-3 sentences, funny, specific to their actual numbers, a little mean but loving",
  "strengths": ["3 specific strengths based on actual data"],
  "red_flags": ["2-3 specific red flags based on actual data"],
  "unsolicited_advice": "one piece of brutally honest advice they didn't ask for",
  "vibe_score": {{
    "creativity": 75,
    "consistency": 60,
    "documentation": {readme_score},
    "originality": 70,
    "chaos_level": 85
  }},
  "final_verdict": "one GenZ sentence that summarizes their whole coding personality"
}}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.9,
        max_tokens=2000,
        response_format={"type": "json_object"}, 
    )
    #print("RAW RESPONSE:", response.choices[0].message.content[:200])  # add this


    raw = response.choices[0].message.content
    print("RAW RESPONSE:", raw[:200])

    # strip markdown
    clean = raw.strip()
    for prefix in ["```json", "```"]:
        if clean.startswith(prefix):
            clean = clean[len(prefix):]
    clean = clean.strip().rstrip("```").strip()

    import re
    # fix trailing commas
    clean = re.sub(r',\s*([}\]])', r'\1', clean)
    # escape unescaped apostrophes inside strings — replace smart quotes
    clean = clean.replace('\u2013', '-').replace('\u2014', '-').replace('\u2018', "'").replace('\u2019', "'")

    # grab first complete JSON object
    start = clean.find("{")
    end = clean.rfind("}") + 1
    clean = clean[start:end]

    try:
        return json.loads(clean)
    except json.JSONDecodeError as e:
        # last resort — use ast literal eval won't work, so return partial
        print("JSON PARSE ERROR:", e)
        print("PROBLEMATIC JSON:", clean[max(0, e.pos-50):e.pos+50])
        raise


# quick test
if __name__ == "__main__":
    from scraper import scrape_github
    from analyzer import analyze

    data = scrape_github("1981Rupal")
    analysis = analyze(data)
    roast = generate_roast(analysis, mode="balanced")
    print(json.dumps(roast, indent=2))