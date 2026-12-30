# The installed Blood v0.0.25. Temporary files go on disk: /tmp is memory on some servers.
export PATH := env("HOME") / ".blood/bin:" + env("PATH")
export BLOOD_CC := env("BLOOD_CC", "/usr/bin/clang-21")
export TMPDIR := env("HOME") / ".cache/blood-live/tmp"

_default:
    @just --list

# Live reload on http://127.0.0.1:18453: save a .blood file and the open pages change. Takes what the binary takes
dev *args: _ready
    ./dev.sh {{args}}

# Run the tests, without a socket
test: _ready
    blood test

# Check the types and the style
check: _ready
    blood check
    blood lint

# Build the binary, one file with everything: ./blood-canvas. With musl it runs on any Linux (x86-64)
package target="": _ready
    blood build --release {{ if target == "" { "" } else { "--target " + target } }} -o ./blood-canvas

# A new clone has the lock file but not the packages
_ready:
    @mkdir -p "$TMPDIR"
    @blood pkg fetch
    @./embed.sh
