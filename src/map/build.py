#!/usr/bin/env python3
"""Build slides/05_methods_map.html, the interactive map of the post-training methods.

    python3 src/map/build.py

The sources are src/map/src/*.ts (data.ts: the questions and the methods; app.ts: the page),
src/map/style.css and src/map/template.html. TypeScript is compiled with tsc (the one of
src/map/node_modules, of src/anim/node_modules, or on the PATH) into src/map/build/map.js, then
the script and the style are inlined into the template. KaTeX, dagre and the fonts come from CDNs.
"""

import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "slides" / "05_methods_map.html"


def tsc():
    for candidate in (HERE / "node_modules/.bin/tsc", ROOT / "src/anim/node_modules/.bin/tsc"):
        if candidate.exists():
            return str(candidate)
    found = shutil.which("tsc")
    if not found:
        sys.exit("tsc not found: run `npm install` in src/anim (or src/map)")
    return found


def main():
    subprocess.run([tsc(), "-p", str(HERE)], check=True)
    js = (HERE / "build" / "map.js").read_text()
    css = (HERE / "style.css").read_text()
    html = (HERE / "template.html").read_text()
    html = html.replace("/*CSS*/", css).replace("/*JS*/", js.replace("</script", "<\\/script"))
    OUT.write_text(html)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(html) // 1024} KB)")


if __name__ == "__main__":
    main()
