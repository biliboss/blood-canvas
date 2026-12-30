# blood-canvas

An infinite canvas on your machine, for the screens your coding agent makes. The agent draws HTML and CSS, you watch it
come, click a part and say what to change. One binary, written in Blood v0.0.25. No account, no cloud, no model inside.

    ./blood-canvas                  # http://127.0.0.1:18453, with the screens in canvas/

Then tell any agent: `Read http://127.0.0.1:18453/skill and show me your screens on the canvas.`

## Where things live

You choose. By default, in the folder where you start it:

    canvas/login.html               one screen, plain HTML. Commit it with your code
    canvas/login.place              its place and size: x y width height
    canvas/components/              the components you add
    canvas/.state/                  comments, old versions, pictures. Git ignores it

A screen that changes on disk, by an editor or by `git pull`, shows within about 1 s.

    blood-canvas [FOLDER] [--state FOLDER] [--port N] [--share]

- `FOLDER`: the screens. `docs/screens`, for example.
- `--state FOLDER`: the rest, on another disk or out of the repository.
- `--port N`: one port for each canvas, when you open more than one.
- `--share`: open to the network too. It needs `CANVAS_KEY` in the environment, with 20 letters or more. Whoever opens the address sees and comments. The secret link, `http://…/#key=<key>`, also draws and deletes. It speaks plain HTTP: put it behind HTTPS outside a network you trust.

## On the page

Wheel or drag to move, pinch or Ctrl/Cmd and wheel to zoom, `1` to see everything. A click on a frame asks for a change to
the part with the red border, a drag moves the frame, and the play button at its top right makes it interactive, until the
stop button or Escape.

## Get it

- Linux, x86-64: `blood-canvas-linux-x86_64` in the [releases](https://github.com/biliboss/blood-canvas/releases). It needs nothing else.
- From the source: `just package`. It needs Blood v0.0.25, clang 21, `just` and `git`. macOS was not tested yet.

## Work on it

    just dev                                  # live reload; takes the same options
    just test                                 # tests without a socket
    python3 review.py                         # every route and stream, on the running canvas (about 70 s)
    some-command | ./draw.py login            # what the command writes shows in a frame

`just dev` also takes a picture of each saved frame with Chrome (`shots.sh`). The binary alone does not.

## License

[MIT](LICENSE). What changed: [CHANGELOG.md](CHANGELOG.md). The site uses the fonts OpenMono and Anton, with their own licenses in `docs/fonts/`. A community project, not made by the Blood team.
