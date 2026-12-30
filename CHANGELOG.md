# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the versions follow [Semantic Versioning](https://semver.org).

## [0.2.0] - unreleased

Local first: the canvas is one binary, and the screens are files in your repository.

### Added

- One file with everything inside: no folder beside it. The Linux build runs on any x86-64 distribution.
- You choose where things live: the folder of the screens, `--state` for the rest, `--port`, `--share`, `--help`.
- A screen changed on disk, by an editor or by git, shows within about 1 s. An agent may just write the file.

### Changed

- The screens live in `canvas/`, for git, and comments, old versions and pictures in `canvas/.state/`, which git ignores. To keep a folder of 0.1.0: `blood-canvas frames --state frames`.
- `--share` with `CANVAS_KEY` takes the place of `PORT`.
- The site is only the landing page.

### Removed

- The canvas inside a link: `link.py`, the page that opened it and its skill. Links made with 0.1.0 do not open any more. The screens are still inside them: the `link.py` of 0.1.0 reads them (`link.py read '<link>' folder`).
- The `Dockerfile`.

## [0.1.0] - 2026-12-30

The first version: agents draw on an infinite canvas, and people watch and comment.

### Draw

- An agent sends a frame of HTML and CSS in pieces, with `curl`. Every open page shows each piece as it comes.
- A frame has any size. Without a place, it gets a free one.
- `patch` changes one passage, `restore` brings the last version back, `remove` takes a frame off.
- `/skill` teaches any agent how to do it.

### Comment

- A click on a part of a frame opens a comment about that part.
- The comment waits until an agent takes it. Only the first one gets it, and after 10 minutes of silence it waits again.
- `/updates/live` tells an agent about a comment as it comes (SSE).

### Look

- Wheel, drag and pinch move the view. The page keeps its view and comes back alone after a restart of the server.
- The play button runs the scripts of a frame, cut off from the canvas.
- A picture of each frame at `/frames/<name>/shot.png`, on a machine with Chrome.

### Draw with less

- 22 components with a URL each, in a dark and a light theme, with measured contrast. An agent can add its own.
- `/mermaid` draws a diagram as SVG.

### Share

- A whole canvas in one link, with no server: `docs/link.py` makes it, `docs/c/` opens it on GitHub Pages, `docs/skill.md` teaches it to any agent, and "Copy for your agent" gives a short command that keeps the comments in the agent's folder.
- Two links: the common one sees and comments, the secret one also draws and deletes (`CANVAS_KEY`).
- A `Dockerfile` for a server online. Its image was not tested yet.
