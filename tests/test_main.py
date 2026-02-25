from unittest.mock import patch, MagicMock
import json
import pytest

from my_py_project.reddit import fetch_top_posts, Post
from my_py_project.main import build_table, save_posts


FAKE_RESPONSE = {
    "data": {
        "children": [
            {
                "data": {
                    "title": "Cool Python trick",
                    "score": 4200,
                    "author": "pythonista",
                    "num_comments": 87,
                    "url": "https://example.com/article",
                    "permalink": "/r/Python/comments/abc/cool_python_trick/",
                    "link_flair_text": "News",
                }
            },
            {
                "data": {
                    "title": "Ask anything thread",
                    "score": 310,
                    "author": "mod_bot",
                    "num_comments": 512,
                    "url": "https://reddit.com/r/Python/comments/xyz/",
                    "permalink": "/r/Python/comments/xyz/ask_anything/",
                    "link_flair_text": None,
                }
            },
        ]
    }
}


@pytest.fixture
def fake_posts():
    return [
        Post(
            rank=1,
            title="Cool Python trick",
            score=4200,
            author="pythonista",
            num_comments=87,
            url="https://example.com/article",
            permalink="https://reddit.com/r/Python/comments/abc/cool_python_trick/",
            flair="News",
        ),
        Post(
            rank=2,
            title="Ask anything thread",
            score=310,
            author="mod_bot",
            num_comments=512,
            url="https://reddit.com/r/Python/comments/xyz/",
            permalink="https://reddit.com/r/Python/comments/xyz/ask_anything/",
            flair=None,
        ),
    ]


def test_fetch_top_posts_returns_posts():
    mock_response = MagicMock()
    mock_response.json.return_value = FAKE_RESPONSE
    mock_response.raise_for_status.return_value = None

    with patch("my_py_project.reddit.requests.get", return_value=mock_response) as mock_get:
        posts = fetch_top_posts("Python", limit=2, time="day")

    mock_get.assert_called_once()
    assert len(posts) == 2

    assert posts[0].rank == 1
    assert posts[0].title == "Cool Python trick"
    assert posts[0].score == 4200
    assert posts[0].author == "pythonista"
    assert posts[0].flair == "News"

    assert posts[1].rank == 2
    assert posts[1].flair is None


def test_fetch_top_posts_passes_params():
    mock_response = MagicMock()
    mock_response.json.return_value = {"data": {"children": []}}
    mock_response.raise_for_status.return_value = None

    with patch("my_py_project.reddit.requests.get", return_value=mock_response) as mock_get:
        fetch_top_posts("worldnews", limit=25, time="week")

    _, kwargs = mock_get.call_args
    assert kwargs["params"]["limit"] == 25
    assert kwargs["params"]["t"] == "week"


def test_build_table_has_correct_title(fake_posts):
    table = build_table(fake_posts, "Python")
    assert "Python" in table.title


def test_build_table_row_count(fake_posts):
    table = build_table(fake_posts, "Python")
    assert table.row_count == 2


def test_save_posts_writes_json(fake_posts, tmp_path):
    output = tmp_path / "posts.json"
    save_posts(fake_posts, str(output))

    data = json.loads(output.read_text())
    assert len(data) == 2
    assert data[0]["title"] == "Cool Python trick"
    assert data[0]["score"] == 4200
    assert data[1]["flair"] is None
