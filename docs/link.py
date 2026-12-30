#!/usr/bin/env python3
"""A whole canvas in one link, with no server. The link carries the frames, and the comments of who opened it.

  python3 link.py make login.html=390x844 prices.html      a link with these files; without a size, 1280x800
  python3 link.py make --from http://127.0.0.1:18453 login  a link with frames of a running canvas; without a name, all of them
  python3 link.py read 'https://…/c/#1…'                    the frames and the comments
  python3 link.py read 'https://…/c/#1…' folder             also saves each frame as folder/<name>.html
"""
import base64, json, os, re, sys, urllib.request, zlib

VIEW = os.environ.get("CANVAS_VIEW", "https://biliboss.github.io/blood-canvas/c/")
LIMIT = 20_000_000


def pack(data):
    squeeze = zlib.compressobj(9, zlib.DEFLATED, -15)
    raw = squeeze.compress(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()) + squeeze.flush()
    return "1" + base64.urlsafe_b64encode(raw).decode().rstrip("=")


def unpack(link):
    code = link.strip().split("#", 1)[-1]
    if code[:1] != "1":
        sys.exit("this link has no canvas")
    tool = zlib.decompressobj(-15)
    try:
        text = tool.decompress(base64.urlsafe_b64decode(code[1:] + "=" * (-len(code[1:]) % 4)), LIMIT)
    except (ValueError, zlib.error):
        sys.exit("the link is cut or changed")
    if not tool.eof:
        sys.exit("the link is cut, or its canvas is too large")
    return json.loads(text)


def get(url):
    with urllib.request.urlopen(url, timeout=20) as answer:
        return answer.read().decode()


def make(args):
    frames, x = [], 0
    if args[:1] == ["--from"]:
        for line in get(args[1] + "/frames").splitlines():
            name, _, *place = line.split()
            if args[2:] and name not in args[2:]:
                continue
            left, top, w, h = map(int, place) if len(place) == 4 else (0, 0, 1280, 800)
            frames.append(dict(name=name, x=left, y=top, w=w, h=h, html=get(f"{args[1]}/frames/{name}")))
    else:
        for arg in args:
            path, _, size = arg.partition("=")
            w, h = map(int, size.split("x")) if size else (1280, 800)
            with open(path, encoding="utf-8") as file:
                frames.append(dict(name=os.path.basename(path).removesuffix(".html"), x=x, y=0, w=w, h=h, html=file.read()))
            x += w + 80
    if not frames:
        sys.exit("no frame to send")
    link = f"{VIEW}#{pack(dict(frames=frames))}"
    print(link)
    print(f"{len(link)} characters" + (": many chats cut a link this long, so test it" if len(link) > 8000 else ""), file=sys.stderr)


def read(link, folder=None):
    data = unpack(link)
    for f in data["frames"]:
        print(f"frame\t{f['name']}\t{f['w']}x{f['h']}")
        if folder:
            # The name comes from the link: it must not leave the folder.
            name = re.sub(r"[^\w-]", "-", f["name"]) or "frame"
            os.makedirs(folder, exist_ok=True)
            with open(os.path.join(folder, name + ".html"), "w", encoding="utf-8") as file:
                file.write(f["html"])
    for c in data.get("comments", []):
        print("comment", c["frame"], c.get("element", ""), " ".join(c["text"].split()), sep="\t")


if len(sys.argv) > 2 and sys.argv[1] == "make":
    make(sys.argv[2:])
elif len(sys.argv) in (3, 4) and sys.argv[1] == "read":
    read(*sys.argv[2:])
else:
    sys.exit(__doc__)
