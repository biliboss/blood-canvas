#!/bin/bash
# Build ui/view.blood to WebAssembly in ui.out/, with the browser host of Blood v0.0.25 plus our exports, push_event and take_pick.
set -euo pipefail
lab="$(cd "$(dirname "$0")/.." && pwd)"
src="$HOME/.cache/blood-live/blood"
export PATH="/usr/lib/llvm-21/bin:$PATH" # wasm-ld
[ -d "$src" ] || git clone -q --depth 1 --branch v0.0.25 https://github.com/anomalyco/blood "$src"
# One lab at a time: two builds together share files of the clone, and one lab got the view of the other.
exec 9> "$HOME/.cache/blood-live/ui.lock"; flock 9
tool="$src/tools/blood-canvas"
mkdir -p "$tool"
cp "$src"/tools/ui-preview/{build.sh,index.html,switches.blood} "$tool/"
cat "$src/tools/ui-preview/frame.blood" "$lab/ui/push.blood" > "$tool/frame.blood"
cp "$lab/ui/package.blood" "$tool/"
out="$lab/ui.next"
nice -n 15 bash "$tool/build.sh" "$lab/ui/view.blood" "$out"
# The host keeps its window private: open one door for the page.
sed -i 's|^    get dead() { return dead },|&\n    push(text) { const b = encoder.encode(text); guard(() => { ensurePlane(planes.input, Math.max(b.length, 1)); new Uint8Array(e.memory.buffer, planes.input.ptr, b.length).set(b); e.push_event(handle, planes.input.ptr, b.length) }) },\n    pick() { return guard(() => { ensurePlane(planes.input, 64); const n = e.take_pick(handle, planes.input.ptr, 64); return decoder.decode(new Uint8Array(e.memory.buffer, planes.input.ptr, n).slice()) }) },|' "$out/window.js"
sed -i "s|load('surface.wasm')|load(new URL('surface.wasm', import.meta.url))|" "$out/host.js"
sed -i 's|^    teardown.announce = announcer.announce|&\n    globalThis.bloodPush = lines => { for (const l of lines) ui.push(l); send() }\n    globalThis.bloodPick = () => ui.pick()|' "$out/host.js"
grep -q 'push(text)' "$out/window.js" && grep -q bloodPush "$out/host.js" || { echo "the browser host changed: push_event is not connected" >&2; exit 1; }
# This host guesses the width of a text and cuts what passes it: let the last letters show.
sed -i 's/      ink.rect(x, y, w, h)$/      ink.rect(x, y, w + 12, h)/' "$out/render.js"
# The same system font on the Mac; elsewhere `system-ui` can be a monospace font.
sed -i 's/system-ui,sans-serif/-apple-system,Helvetica,Arial,sans-serif/g' "$out/render.js"
# Always Canvas 2D: with WebGPU, Safari on a Mac lost texts and boxes.
sed -i "s/if (typeof navigator !== 'undefined' && navigator.gpu) {/if (false) {/" "$out/render.js"
grep -q 'if (false) {' "$out/render.js" || { echo "the browser host changed: WebGPU is still on" >&2; exit 1; }
rm -rf "$lab/ui.out"; mv "$out" "$lab/ui.out"
