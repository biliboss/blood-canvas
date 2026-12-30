#!/bin/bash
# Writes assets.c, which puts our own files inside the binary: the page, the log pane, the skill and the components.
set -euo pipefail
cd "$(dirname "$0")"
[ -f ui.out/surface.wasm ] || ui/build.sh
files=(page.html skill.md components/*.html ui.out/{surface.wasm,ui.wgsl,abi.js,trap.js,host.js,window.js,render.js,editor.js})
{
  printf '// Made by embed.sh.\n#include <stddef.h>\n#include <stdint.h>\n#include <string.h>\n'
  for i in "${!files[@]}"; do printf 'static const unsigned char f%d[] = {\n#embed "%s"\n};\n' "$i" "${files[i]}"; done
  printf 'static const char names[] = "'; for f in components/*.html; do printf '%s\\n' "$(basename "$f" .html)"; done; printf '";\n'
  printf 'static const struct { const char *name; const void *data; size_t size; } all[] = {\n    { "components", names, sizeof names - 1 },\n'
  for i in "${!files[@]}"; do printf '    { "%s", f%d, sizeof f%d },\n' "${files[i]}" "$i" "$i"; done
  cat <<'C'
};
// The size of a file, and its bytes when they fit in `out`. 0: there is no such file.
uint64_t canvas_asset(const uint8_t *name, size_t n, uint8_t *out, size_t room) {
    for (size_t i = 0; i < sizeof all / sizeof *all; i++) {
        if (strlen(all[i].name) != n || memcmp(all[i].name, name, n)) continue;
        if (room >= all[i].size) memcpy(out, all[i].data, all[i].size);
        return all[i].size;
    }
    return 0;
}
C
} > assets.next
cmp -s assets.next assets.c 2>/dev/null && rm assets.next || mv assets.next assets.c
