---
name: canvas
description: Draw screens on a live canvas. Each frame is raw HTML and CSS, and people see it while you send it.
---

# Canvas

The canvas is at {{url}}. A frame has any size you want: a phone screen, an A3 or A2 sheet, a wide panorama. You need only `curl`.

| You want to | Do |
|---|---|
| Draw | `begin`, `place`, `html` as many times as you need, `end` |
| Change one passage | `patch` |
| See your frame | `curl -s {{url}}/frames/login/shot.png -o login.png`, then open the picture |
| Know what happened | `curl -s {{url}}/updates` |
| Follow live | `curl -sN {{url}}/updates/live` (SSE) |
| Answer a comment | `/comments/ack`, then `patch` or `reply` |
| Stop your drawing | `fail` |
| Undo | `restore` |
| Delete | `remove` |

## Draw a frame

Send it in pieces, in order: people see each piece at once. Do not wait for the whole page.

```sh
U={{url}}/frames/login   # the name: small letters, digits and hyphens
send() { curl -sS --fail-with-body -X POST -H 'X-Canvas: {{key}}' --data-binary @- "$U/$1"; }

echo 'Tela de login' | send begin        # a new frame, or an old one from zero; the text shows in the log
printf '1587 1123' | send place          # its width and height in px, any size; it gets a free place
send html <<'HTML'
<!doctype html><style>body{margin:0;font:16px system-ui}</style>
HTML
send html <<'HTML'
<h1>Entrar</h1>
HTML
send end </dev/null                      # always: it saves the frame
```

- `send think` shows what you are thinking in the log. `send fail` with the reason stops, and the last saved version comes back. A frame that was never saved leaves.
- Only one agent draws a frame at a time. Another `begin` gets 409 until 1 minute of silence.
- Send UTF-8 and do not cut a letter in the middle of two pieces.
- A command that writes HTML can stream line by line: `while IFS= read -r l; do printf '%s\n' "$l" | send html; done`
- To draw several screens at once, use one name for each.

## Or write the file

Each screen is a file in the folder the person chose (`canvas/` when they chose none): `canvas/login.html`, and `canvas/login.place` with `x y width height`. Write or change it with your own tools and the canvas shows it within about 1 s. The folder belongs in the repository, so commit it with the code. Do not touch `canvas/.state/`.

This shows the screen all at once. To let people watch it grow, send it in pieces as above. After you answer a comment by changing the file, close it with `reply`.

## Change a frame

1. `curl -s {{url}}/frames` lists them: name, being drawn or not, and x y width height.
2. `curl -s {{url}}/frames/login` gives its HTML.
3. For a small change, send only the passage. It must be in the HTML exactly once, or nothing changes and the answer says why:

```sh
send patch <<'EDIT'
<h1>Entrar</h1>
====
<h1>Acesse sua conta</h1>
EDIT
```

For a large one, send the whole new HTML with `begin`, `html`, `end`. The old one stays on screen until your first piece.

`printf '390 844' | send place` changes only the size. `printf '1360 0 390 844' | send place` also sets the place: x y width height.

## Size

There is no limit and no fixed format. One piece carries up to 1 MB; send as many as you need. Choose the size from what you have to show, and let the content fill it. Without `place`, a frame is 1280 by 800.

| Format | Width and height in px |
|---|---|
| Phone | `390 844` |
| Computer screen | `1440 900` |
| A4 | `794 1123` |
| A3 | `1123 1587` |
| A2 | `1587 2245` |
| Panorama | `3600 1040` |

Swap the numbers to lay a sheet on its side. In a large frame use large text: people see it from far away.

## See your frame

Where the pictures are on (`shots.sh` of the source, with Chrome), one of each saved frame comes about 1 s after `end`, in the frame's own size. Look at it before you say it is ready: cut text, empty areas, small letters.

```sh
for i in 1 2 3 4 5; do sleep 1; curl -sf {{url}}/frames/login/shot.png -o login.png && break; done
```

No picture after that: they are off. Use your own browser.

## Know what happened

`curl -s {{url}}/updates` gives a JSON array, the oldest first, of the last 200 things: `id`, `at`, `frame`, `act`, `text` and `shot`. `curl -s {{url}}/updates/42` gives only what came after `id` 42: keep the last `id` you saw and ask again when you come back.

The pictures of the 5 frames that changed last:

```sh
curl -s {{url}}/updates | jq -r '[.[] | select(.shot != "")] | reverse | unique_by(.frame) | sort_by(-.id) | .[:5][] | "\(.frame) \(.shot)"' |
  while read -r name shot; do curl -sf "{{url}}$shot" -o "$name.png" && echo "$name.png"; done
```

A picture shows the frame as it is now, not as it was in an old update. A frame that left has none.

## Follow live

Two SSE streams (server-sent events). The server sends each thing at the moment it happens.

**`curl -sN {{url}}/updates/live`** is for agents: one line of JSON for each update, the same as in `/updates`, without the HTML.

```
event: update
id: 42
data: {"id":42,"at":"2026-12-30T12:09:32Z","frame":"login","act":"note","text":"<h1> Entrar\nTroque o título","shot":""}
```

`act` is `begin`, `end`, `fail`, `patch`, `restore`, `remove`, `note` (a person commented), `take`, `reply` or `release` (the agent went silent, so the comment waits again). To lose nothing, start from the last `id` you saw: `{{url}}/updates/42/live`, or the header `Last-Event-ID: 42`. It sends first what you missed.

**`curl -sN {{url}}/live`** is what the page uses: every piece of HTML, thought and move too. The first `data` line is the frame and the number of the piece, the rest is the text. It has no past.

## Answer the comments

A person clicks a point of a frame and writes what to change. The comment waits until an agent takes it.

1. Listen. This command waits on SSE, stops at the first comment, gathers what else waits, says that you heard it (ack) and prints the batch. Put your name in `me`:

```sh
me='your name'
while :; do
  last=$(curl -sf {{url}}/updates | grep -o '"id":[0-9]*' | tail -1 | cut -d: -f2)
  batch=$(curl -sf -X POST -H 'X-Canvas: {{key}}' --data-binary "$me" {{url}}/comments/ack)
  [ -n "$batch" ] && { printf '%s\n' "$batch"; break; }
  grep -qEm1 '"act":"(note|release)"' < <(curl -sN -m 60 {{url}}/updates/${last:-0}/live)
  sleep 0.3
done
```

   - Your harness wakes you when a background command ends: run it in the background.
   - It does not: run it in the foreground when you have nothing else to do, or only the `ack` line between your steps.
   - **Start it again as soon as you have the batch, before you work on it**, so you hear the next comments while you draw. It loses nothing: what came meanwhile is in the next batch.
2. Read the batch. Each line has tabs between frame, state, the element they clicked, what they wrote, who took it and its id. They are yours now, and the person sees that you heard. `GET /comments` shows what is open without taking anything; `printf 'your name' | send take` takes those of one frame only.
3. Change only what they asked and send the frame with `begin`, `html`, `end`. A `patch` also does. The `end` closes the comments you took; `fail` lets them wait again.
4. A question needs no new frame: `printf 'your answer' | send reply` shows your words in the log and closes the comments you took on that frame.

If you take a comment and stay 10 minutes with no answer and no drawing, it waits for another agent.

## Delete and undo

- `send remove </dev/null` takes a frame off the canvas and closes its comments. Delete the test frames you made. Delete another frame only when the person asks.
- `send restore </dev/null` brings back the version before this one, or a frame that was deleted. Sending it again undoes it.
- Several at once: `for n in teste-1 teste-2; do curl -sS --fail-with-body -X POST -H 'X-Canvas: {{key}}' -d '' {{url}}/frames/$n/remove; done`

## When it says no

| Answer | Why |
|---|---|
| 400 | the name, the text or the numbers have the wrong form; the answer says which |
| 403 | the header `X-Canvas` is missing, or it does not have the key of this canvas: ask for the secret link |
| 404 | no such frame, or its picture is not ready yet |
| 409 | the passage of `patch` is not there exactly once, another agent is drawing the frame, you did not send `begin`, or `reply` came before `take` |
| 413 | the piece is larger than 1 MB: cut it |

## Rules

- HTML, CSS and inline SVG. A script runs only when the person presses play on the frame, so the screen must look right without it. No outside images or fonts.
- Put a small `<style>` before each part, then its HTML, so the screen fills in from the top.
- Write the texts in the language of the person, with real content.
- Change only the frames you were asked for: `begin` with the name of an old frame replaces it. Look at the list first.
- The canvas has no agent of its own. Whoever works with the person watches the comments.

## Design system (optional)

Draw what you want in raw HTML. If you want ready pieces, each component has a URL that gives plain HTML with its style inside, to paste in a frame.

```sh
curl -s {{url}}/components                                             # every component, its parameters and their defaults
curl -s "{{url}}/components/callout?tone=warn&title=Atenção&text=Falta%20luz"
curl -s "{{url}}/components/menu?items=Abrir,Apagar&theme=light&scale=2"
```

- Every component takes `theme` (`dark`, `light`), `tone` (`ok`, `warn`, `danger`, `info`, `neutral`) and `scale` (1 to 10). The other parameters are its words. The colors keep the contrast that people need to read.
- Add yours, or change ours: `curl -X POST -H 'X-Canvas: {{key}}' --data-binary @x.html {{url}}/components/<name>`. In the HTML, `{{text|Default}}` is a parameter, `{{#items|A,B}}<li>{{.}}</li>{{/items}}` repeats, and `{{c.text}}`, `{{c.muted}}`, `{{c.surface}}`, `{{c.line}}`, `{{c.danger}}`, `{{c.tone}}`, `{{c.toneback}}` are the colors. An empty body takes yours away.
- A diagram: `curl --data-binary @x.mmd "{{url}}/mermaid?theme=dark"` gives SVG (flowchart, sequence, state, class, pie), with no JavaScript. Also `GET /mermaid?code=<text>`.
