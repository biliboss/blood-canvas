# The installed Blood v0.0.25. Temporary files go on disk: /tmp is memory on some servers.
export PATH := env("HOME") / ".blood/bin:" + env("PATH")
export BLOOD_CC := env("BLOOD_CC", "/usr/bin/clang-21")
export TMPDIR := env("HOME") / ".cache/blood-live/tmp"

_default:
    @just --list

# Live reload on http://127.0.0.1:18453: save a .blood file and the open pages change
dev: _ready
    ./dev.sh

# Run the tests, without a socket
test: _ready
    blood test

# Check the types and the style
check: _ready
    blood check
    blood lint

# Build what the Dockerfile carries: the server and the panel
package: _ready
    ui/build.sh
    blood build --release -o ./canvas

# A new clone has the lock file but not the packages
_ready:
    @mkdir -p "$TMPDIR"
    @blood pkg fetch
