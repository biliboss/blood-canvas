# blood-canvas

An infinite canvas in Blood v0.0.25. Agents draw frames of raw HTML and CSS, and you see each one while the agent writes it.

    just dev                                  # the server, http://127.0.0.1:18453
    some-command | ./draw.py login            # what the command writes shows in a frame
    curl -s 127.0.0.1:18453/updates           # what happened, as a JSON array
    curl -sN 127.0.0.1:18453/updates/live     # the same, as it happens (SSE)
    python3 review.py                         # tests every route and stream (about 70 s)
    curl -s 127.0.0.1:18453/comments          # what a person asked for on the page

On the page: wheel or drag to move, pinch or Ctrl/Cmd and wheel to zoom, `1` to see everything. A click on a frame
asks for a change to the part with the red border, a drag moves the frame, and the play button at its top right (or two clicks)
makes it interactive, until the stop button or Escape.

`/skill` tells any agent how to draw and how to answer the comments (`skill.md`). `shots.sh` takes a picture of each saved frame with Chrome. There is no model in here.

## Free: in a link, with no server

On GitHub Pages, any agent learns it from `docs/skill.md`.

    docs/link.py make login.html=390x844 prices.html     # prints one link with both frames
    docs/link.py read 'https://…/c/#1…'                  # the frames and the comments of a link

The canvas is compressed (deflate) in base64url after the `#`, which a browser never sends to the server. `docs/c/` opens it on
GitHub Pages. A person clicks a part and comments. "Copy for your agent" gives a
short command with only the comments, and the agent keeps them in `canvas/comments.jsonl`. "Copy link" gives a new link with
everything, for another person. It is not live: each change is another link.
Who has the link has the canvas. Large frames make a long link, which many chats cut.

## Online

`just package`, then the `Dockerfile` makes the image. It needs two variables, and a volume at `/app/frames`:

- `PORT`: the host sets it. With it the server listens to all, and refuses to start without a key.
- `CANVAS_KEY`: 20 letters or more. Whoever has the common link sees and comments. The secret link, `https://…/#key=<key>`, also moves frames and copies the instruction with which an agent draws.

One server is one canvas. The pictures (`shot.png`) need Chrome, so they do not exist in the image.

## License

[MIT](LICENSE). What changed: [CHANGELOG.md](CHANGELOG.md). The site uses the fonts OpenMono and Anton, with their own licenses in `docs/fonts/`. A community project, not made by the Blood team.
