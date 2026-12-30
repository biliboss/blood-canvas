#!/usr/bin/env python3
"""Streams the HTML that a command writes into a frame of the canvas, piece by piece.

some-command | ./draw.py login      # CANVAS_PORT: another port than 18453
"""
import codecs, http.client, os, sys


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    server = http.client.HTTPConnection("127.0.0.1", int(os.environ.get("CANVAS_PORT", 18453)), timeout=20)

    def send(act, text=""):
        server.request("POST", f"/frames/{sys.argv[1]}/{act}", text.encode(), {"X-Canvas": "1"})
        reply = server.getresponse()
        body = reply.read().decode()
        if reply.status != 200:
            sys.exit(f"the canvas said no: {reply.status} {body}")

    send("begin")
    # A letter of more than one byte can come cut in the middle.
    decoder = codecs.getincrementaldecoder("utf-8")("replace")
    while chunk := os.read(0, 4096):
        if text := decoder.decode(chunk):
            send("html", text)
    send("end")


main()
