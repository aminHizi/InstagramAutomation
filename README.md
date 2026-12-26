# Instagram post planner

Write your posts in a spreadsheet, check them, and see how the grid will look before you publish.

![A week of posts shown as a grid](docs/plan.png)

It never logs in to Instagram and never posts for you.

## Use it

You need Python 3.10 or newer, and nothing else.

1. Fill in `posts.csv`: the date, a title, the caption and, if you have one, the image file.
2. Run `python core.py posts.csv`.
3. Open `plan.html`.

It warns you about:

- a missing or too long caption
- too many hashtags
- an image file it can't find

The limits are at the top of `core.py`.

## Test it

`python -m unittest`
