from collections import Counter
from datetime import datetime, timezone


def analyze(scraped_data):
    profile = scraped_data.get("profile", {})
    repos = scraped_data.get("repos", [])
    languages = scraped_data.get("languages", {})

    readme_score = _readme_score(repos)  # calculate ONCE here

    return {
        "identity": _identity(profile),
        "language_profile": _language_profile(languages),
        "project_profile": _project_profile(repos),
        "readme_score": readme_score,
        "personality_signals": _personality_signals(profile, repos, languages, readme_score),
    }


def _identity(profile):
    return {
        "username": profile.get("username"),
        "name": profile.get("name"),
        "bio": profile.get("bio"),
        "followers": profile.get("followers"),
        "following": profile.get("following"),
        "public_repos": profile.get("public_repos"),
        "account_age_years": _account_age(profile.get("created_at")),
    }


def _account_age(created_at):
    if not created_at:
        return 0
    created = datetime.strptime(created_at, "%Y-%m-%dT%H:%M:%SZ")
    delta = datetime.now(timezone.utc).replace(tzinfo=None) - created
    return round(delta.days / 365, 1)


def _language_profile(languages):
    if not languages:
        return {"top_language": None, "diversity_score": 0, "breakdown": {}}

    total = sum(languages.values())
    breakdown = {
        lang: round((bytes / total) * 100, 1)
        for lang, bytes in sorted(languages.items(), key=lambda x: -x[1])
    }
    top = list(breakdown.keys())[0] if breakdown else None
    diversity = len(breakdown)

    return {
        "top_language": top,
        "diversity_score": diversity,
        "breakdown": breakdown,
    }


def _project_profile(repos):
    if not repos:
        return {}

    original = [r for r in repos if not r.get("is_fork")]
    forked = [r for r in repos if r.get("is_fork")]
    total_stars = sum(r.get("stars", 0) for r in repos)
    has_descriptions = sum(1 for r in repos if r.get("description"))
    avg_size = sum(r.get("size", 0) for r in repos) / len(repos) if repos else 0

    all_topics = []
    for r in repos:
        all_topics.extend(r.get("topics", []))
    top_topics = [t for t, _ in Counter(all_topics).most_common(5)]
    focus = _detect_focus(repos)

    return {
        "total_repos": len(repos),
        "original_repos": len(original),
        "forked_repos": len(forked),
        "total_stars": total_stars,
        "repos_with_description": has_descriptions,
        "avg_repo_size_kb": round(avg_size),
        "top_topics": top_topics,
        "focus_area": focus,
    }


def _detect_focus(repos):
    keywords = {
        "ML/AI": ["ml", "ai", "deep-learning", "neural", "nlp", "pytorch", "tensorflow", "model"],
        "Web Dev": ["web", "frontend", "backend", "api", "flask", "django", "react", "html"],
        "Data": ["data", "analysis", "visualization", "pandas", "tableau", "dashboard"],
        "IoT/Embedded": ["iot", "arduino", "embedded", "sensor", "hardware"],
        "Security": ["security", "hacking", "ctf", "exploit", "crypto"],
    }
    scores = {k: 0 for k in keywords}
    for repo in repos:
        text = " ".join([
            (repo.get("name") or ""),
            (repo.get("description") or ""),
            " ".join(repo.get("topics", [])),
            (repo.get("readme_snippet") or ""),
        ]).lower()
        for area, kws in keywords.items():
            for kw in kws:
                if kw in text:
                    scores[area] += 1

    top = sorted(scores.items(), key=lambda x: -x[1])
    return [area for area, score in top if score > 0][:2] or ["General"]


def _readme_score(repos):
    if not repos:
        return 0
    with_readme = sum(1 for r in repos if r.get("readme_snippet"))
    score = round((with_readme / len(repos)) * 100)
    return score


def _personality_signals(profile, repos, languages, readme_score=0):
    signals = []

    lang_count = len(languages)
    if lang_count == 1:
        signals.append("language_loyalist")
    elif lang_count >= 6:
        signals.append("polyglot")

    if readme_score >= 70:
        signals.append("documentation_nerd")
    elif readme_score < 30:
        signals.append("ships_first_documents_never")

    total = len(repos)
    forks = sum(1 for r in repos if r.get("is_fork"))
    if total > 0 and forks / total > 0.6:
        signals.append("big_learner_not_builder_yet")
    elif total > 0 and forks / total < 0.2:
        signals.append("original_builder")

    total_stars = sum(r.get("stars", 0) for r in repos)
    if total_stars == 0:
        signals.append("builds_for_themselves")
    elif total_stars >= 50:
        signals.append("community_recognized")

    bio = profile.get("bio") or ""
    if len(bio) > 10:
        signals.append("has_a_personal_brand")
    else:
        signals.append("lets_code_speak")

    return signals


if __name__ == "__main__":
    import json
    from scraper import scrape_github
    data = scrape_github("1981Rupal")
    analysis = analyze(data)
    print(json.dumps(analysis, indent=2))