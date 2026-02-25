import requests
from dataclasses import dataclass


HEADERS = {"User-Agent": "my_py_project/0.1 (reddit fetcher)"}
BASE_URL = "https://www.reddit.com/r/{subreddit}/top.json"


@dataclass
class Post:
    rank: int
    title: str
    score: int
    author: str
    num_comments: int
    url: str
    permalink: str
    flair: str | None


def fetch_top_posts(subreddit: str, limit: int = 10, time: str = "day") -> list[Post]:
    url = BASE_URL.format(subreddit=subreddit)
    params = {"limit": min(limit, 100), "t": time}

    response = requests.get(url, headers=HEADERS, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()
    children = data.get("data", {}).get("children", [])

    posts = []
    for i, child in enumerate(children, start=1):
        d = child["data"]
        posts.append(Post(
            rank=i,
            title=d["title"],
            score=d["score"],
            author=d["author"],
            num_comments=d["num_comments"],
            url=d["url"],
            permalink=f"https://reddit.com{d['permalink']}",
            flair=d.get("link_flair_text"),
        ))

    return posts
