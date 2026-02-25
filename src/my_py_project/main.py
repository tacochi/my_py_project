import argparse
import json
import sys

from rich.console import Console
from rich.table import Table
from rich import box

from my_py_project.reddit import fetch_top_posts, Post

console = Console()


def build_table(posts: list[Post], subreddit: str) -> Table:
    table = Table(
        title=f"r/{subreddit} — Top Posts",
        box=box.ROUNDED,
        show_lines=True,
        highlight=True,
    )
    table.add_column("#", style="dim", width=4, justify="right")
    table.add_column("Score", style="bold yellow", width=8, justify="right")
    table.add_column("Title", style="bold", min_width=40)
    table.add_column("Author", style="cyan", width=20)
    table.add_column("Comments", style="green", width=10, justify="right")

    for post in posts:
        flair = f"  [dim][{post.flair}][/dim]" if post.flair else ""
        title_cell = f"[link={post.permalink}]{post.title}[/link]{flair}"
        table.add_row(
            str(post.rank),
            f"{post.score:,}",
            title_cell,
            f"u/{post.author}",
            str(post.num_comments),
        )

    return table


def save_posts(posts: list[Post], path: str) -> None:
    data = [
        {
            "rank": p.rank,
            "title": p.title,
            "score": p.score,
            "author": p.author,
            "num_comments": p.num_comments,
            "url": p.url,
            "permalink": p.permalink,
            "flair": p.flair,
        }
        for p in posts
    ]
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    console.print(f"\n[dim]Saved {len(posts)} posts to {path}[/dim]")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="reddit-fetch",
        description="Fetch top posts from a subreddit.",
    )
    parser.add_argument("subreddit", help="Subreddit name (without r/)")
    parser.add_argument("-n", "--limit", type=int, default=10, help="Number of posts (max 100)")
    parser.add_argument(
        "-t", "--time",
        choices=["hour", "day", "week", "month", "year", "all"],
        default="day",
        help="Time filter (default: day)",
    )
    parser.add_argument("-s", "--save", metavar="FILE", help="Save results to a JSON file")

    args = parser.parse_args()

    try:
        posts = fetch_top_posts(args.subreddit, limit=args.limit, time=args.time)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}", file=sys.stderr)
        sys.exit(1)

    if not posts:
        console.print(f"[yellow]No posts found for r/{args.subreddit}[/yellow]")
        return

    table = build_table(posts, args.subreddit)
    console.print(table)

    if args.save:
        save_posts(posts, args.save)


if __name__ == "__main__":
    main()
