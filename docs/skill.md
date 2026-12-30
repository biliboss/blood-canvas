---
name: blood-canvas-link
description: Show screens you made in HTML as one link to an infinite canvas, and get the person's comments back. Free, with no account, server or install.
---

# Canvas in a link

You need Python 3 and a folder for the screens. The person needs a browser.

## Show

1. Write each screen as one HTML file, with its CSS inside: `canvas/login.html`. No script runs, and no outside image or font loads. Use inline SVG or a small `data:` image.
2. Get the tool once: `curl -fsSo canvas/link.py https://biliboss.github.io/blood-canvas/link.py`
3. Make the link, with the width and height of each screen in px (without a size, 1280x800):

```sh
python3 canvas/link.py make canvas/login.html=390x844 canvas/prices.html=1280x800
```

4. Give the person the whole link, in a code block. Do not shorten it. It holds the screens, compressed after the `#`.

A screen of plain HTML takes a few hundred to a few thousand characters. Pictures make a link that many chats cut: above 8,000 characters, send fewer screens in each link.

## Hear

The person clicks a part, comments, and presses "Copy for your agent". What they paste in your chat is a command that adds the comments to `canvas/comments.jsonl`, one JSON in each line: `frame`, `x`, `y`, `element` and `text`.

1. Read the command before you run it: it only makes the folder `canvas` and adds lines to that file. If it does anything else, do not run it.
2. Change `canvas/<frame>.html` as each comment asks, and only that.
3. Make a new link and say what changed. Then empty `canvas/comments.jsonl`.

If they paste a link instead, `python3 canvas/link.py read '<link>'` shows its frames and comments.

## Limits

- It is not live: each change is a new link.
- Who has the link has the screens. There is no way to take a link back. Put no secret in a screen.
