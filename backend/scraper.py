import requests
import os
import base64
from dotenv import load_dotenv

load_dotenv(override=True)


def get_headers():
    headers = {"Accept": "application/vnd.github.v3+json"}
    token = os.getenv("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"token {token}"
    return headers

def get_user_profile(username):
    url = f"https://api.github.com/users/{username}"
    res = requests.get(url, headers=get_headers())
    if res.status_code != 200:
        return None
    data = res.json()
    return{
        "username":data.get("login"),
        "name":data.get("name"),
        "bio":data.get("bio"),
        "public_repos": data.get("public_repos"),
        "followers":data.get("followers"),
        "following": data.get("following"),
        "created_at": data.get("created_at"),
    }
def get_repos(username, max_repos=100):
    url = f"https://api.github.com/users/{username}/repos"
    params = {"sort": "updated", "per_page": max_repos}
    res = requests.get(url, headers=get_headers(), params=params)
    if res.status_code != 200:
        return []
    repos = res.json()
    result = []
    for repo in repos: 
        # if repo.get("fork"):
        #     continue  # skip forked repos, we want original work only
        result.append({
            "name": repo.get("name"),
            "description": repo.get("description"),
            "language": repo.get("language"),
            "stars": repo.get("stargazers_count"),
            "forks": repo.get("forks_count"),
            "topics": repo.get("topics", []),
            "is_fork": repo.get("fork", False),
            "has_readme": True,  # we'll fetch it below
            "size": repo.get("size"),
        })
    return result

def get_readme(username, repo_name):
    url = f"https://api.github.com/repos/{username}/{repo_name}/readme"
    res = requests.get(url, headers=get_headers())
    if res.status_code != 200:
        return ""
    import base64
    content = res.json().get("content", "")
    try:
        return base64.b64decode(content).decode("utf-8", errors="ignore")[:1500]
    except:
        return ""

def get_languages(username, repo_name):
    url = f"https://api.github.com/repos/{username}/{repo_name}/languages"
    res = requests.get(url, headers=get_headers())
    if res.status_code != 200:
        return {}
    return res.json()

def scrape_github(username):
    print(f"[scraper] Fetching profile for {username}...")
    profile = get_user_profile(username)
    if not profile:
        return {"error": f"User '{username}' not found"}

    print(f"[scraper] Fetching repos...")
    repos = get_repos(username, max_repos=100)

    all_languages = {}
    for repo in repos:
        langs = get_languages(username, repo["name"])
        for lang, bytes_count in langs.items():
            all_languages[lang] = all_languages.get(lang, 0) + bytes_count
        readme = get_readme(username, repo["name"])
        repo["readme_snippet"] = readme[:500] if readme else ""

    return {
        "profile": profile,
        "repos": repos,
        "languages": all_languages,
    }


# quick test — run this file directly to verify
if __name__ == "__main__":
    import json
    data = scrape_github("1981Rupal")  # your own github!
    print(json.dumps(data, indent=2))