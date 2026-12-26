"""Plan a week of Instagram posts: check each one, then preview the grid.

    python core.py posts.csv

It never logs in to Instagram and never posts. You publish the posts yourself.
"""
import csv
import html
import re
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# Limits to check against. Change them if Instagram changes its rules.
MAX_CAPTION = 2200
MAX_HASHTAGS = 5
COLUMNS = ("when", "title", "caption", "image")
COLORS = ("#e4572e", "#17827f", "#f2b134", "#5b3f8c", "#2d6cdf", "#d64078")


@dataclass
class Post:
    when: datetime
    title: str
    caption: str
    image: str = ""


def read_posts(path: Path) -> list[Post]:
    """Read the CSV and return the posts in the order they go out."""
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        missing = [c for c in COLUMNS if c not in (rows.fieldnames or [])]
        if missing:
            raise ValueError(f"{path.name} is missing these columns: {', '.join(missing)}")
        posts = []
        for number, row in enumerate(rows, start=2):
            try:
                when = datetime.strptime((row["when"] or "").strip(), "%Y-%m-%d %H:%M")
            except ValueError:
                raise ValueError(f"Line {number}: write the date like 2030-01-31 18:00") from None
            posts.append(Post(when, *((row[c] or "").strip() for c in COLUMNS[1:])))
    return sorted(posts, key=lambda p: p.when)


def problems(post: Post, folder: Path) -> list[str]:
    """Everything to fix before this post goes out."""
    found = []
    if not post.caption:
        found.append("no caption")
    if len(post.caption) > MAX_CAPTION:
        found.append(f"caption is {len(post.caption) - MAX_CAPTION} characters too long")
    tags = re.findall(r"#\w+", post.caption)
    if len(tags) > MAX_HASHTAGS:
        found.append(f"{len(tags)} hashtags, the limit is {MAX_HASHTAGS}")
    if post.image and not (folder / post.image).is_file():
        found.append(f"image not found: {post.image}")
    return found


def preview(posts: list[Post], folder: Path) -> str:
    """The plan as a web page. The newest post comes first, like on a profile."""
    cards = []
    for i, post in reversed(list(enumerate(posts))):
        issues = problems(post, folder)
        style = f"background:{COLORS[i % len(COLORS)]}"
        picture = f"<b>{html.escape(post.title)}</b>"
        if post.image and (folder / post.image).is_file():
            picture = f'<img src="{html.escape(post.image)}" alt="{html.escape(post.title)}">'
        state = f'<p class="fix">Fix: {html.escape("; ".join(issues))}</p>' if issues else '<p class="ok">Ready</p>'
        cards.append(
            f'<article><div class="pic" style="{style}">{picture}</div>'
            f"<time>{post.when:%A %d %B, %H:%M}</time><p>{html.escape(post.caption)}</p>{state}</article>"
        )
    return PAGE.replace("{cards}", "\n".join(cards))


PAGE = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Post plan</title>
<style>
body { margin: 0; padding: 32px 20px 60px; background: #fff; color: #1c1c22; font: 16px/1.5 "Segoe UI", system-ui, sans-serif; }
main { max-width: 960px; margin: auto; }
h1 { margin: 0 0 22px; font-size: 30px; }
.grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 26px 14px; }
.pic { display: grid; place-items: center; aspect-ratio: 4 / 5; padding: 18px; overflow: hidden; border-radius: 6px; }
.pic b { color: #fff; font-size: clamp(16px, 3.4vw, 32px); line-height: 1.15; text-align: center; text-shadow: 0 1px 3px #0009; }
.pic img { width: calc(100% + 36px); height: calc(100% + 36px); object-fit: cover; }
time { display: block; margin-top: 10px; font-weight: 600; }
p { margin: 4px 0; overflow-wrap: anywhere; }
.ok { color: #0a7040; font-weight: 600; } .fix { color: #b3261e; font-weight: 600; }
@media (max-width: 640px) { .grid { grid-template-columns: repeat(2, 1fr); } }
</style>
<main><h1>Post plan</h1><div class="grid">
{cards}
</div></main></html>
"""


def main() -> int:
    if len(sys.argv) != 2:
        print("Use it like this: python core.py posts.csv")
        return 2
    source = Path(sys.argv[1])
    try:
        posts = read_posts(source)
    except (OSError, ValueError) as error:
        print(error)
        return 1
    for post in posts:
        issues = problems(post, source.parent)
        print(f"{post.when:%a %d %b %H:%M}  {post.title}: {'; '.join(issues) or 'ready'}")
    target = source.with_name("plan.html")
    target.write_text(preview(posts, source.parent), encoding="utf-8")
    print(f"\nOpen {target} to see the grid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
