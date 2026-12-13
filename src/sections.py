"""The sections of the lectures, and the dependencies between them.

A lecture src/NN_name.qmd is a YAML header followed by a list of includes of its parts, in
src/NN_name/: intro.qmd (title slides, outline, setup of the lab), one file per section
NN_slug.qmd, and closing.qmd (questions to explore, summary), when the lecture has one.

Numbering. Section S of Part P has the identifier "P.S" (Section 3 of Part 2 is "2.3"), and
"P" alone stands for the whole of Part P. A section declares what it builds on in the attribute
`requires` of its heading, for example

    # 3. Residuals and Normalization {#3-residual requires="2.1 1"}

The intro of its lecture is always required and never listed. formats.lua shows the line
"Builds on: ..." under the heading, with links, from the registry src/sections.json.

Run `python3 src/sections.py` (render.py runs it too) to
- check that every section declares the sections whose code it uses: one kernel runs a whole
  lecture, so a section that uses a name defined by another section must come after it;
- write src/sections.json, the registry of the parts, sections, titles and dependencies;
- with --graph, print the dependencies; with --suggest, print the `requires` each section
  should declare (code dependencies plus backward references in the prose), without writing.
"""

import builtins
import json
import re
import symtable
import sys
import textwrap
from pathlib import Path

SRC = Path(__file__).resolve().parent
INCLUDE = re.compile(r"^\{\{<\s*include\s+(\S+)\s*>\}\}\s*$")
HEADING = re.compile(r"^# (\d+)\.\s+(.*?)\s*(\{(.*)\})?\s*$")


def decks():
    return sorted(SRC.glob("[0-9][0-9]_*.qmd"))


def parts(deck: Path):
    """The files included by a lecture, in order."""
    out = []
    for line in deck.read_text(encoding="utf-8").split("\n"):
        m = INCLUDE.match(line.strip())
        if m:
            out.append(deck.parent / m.group(1))
    return out


def expand(deck: Path) -> str:
    """The text of a lecture with its includes replaced by the files they include."""
    def sub(line):
        m = INCLUDE.match(line.strip())
        return (deck.parent / m.group(1)).read_text(encoding="utf-8").rstrip("\n") if m else line
    return "\n".join(sub(l) for l in deck.read_text(encoding="utf-8").split("\n"))


def mtime(deck: Path) -> float:
    """The last modification of a lecture: its file or one of its parts."""
    return max([deck.stat().st_mtime] + [p.stat().st_mtime for p in parts(deck) if p.exists()])


# ------------------------------------------------------------------------------- sections

def heading(path: Path):
    """(number, title, attributes) of the section heading of a part, or None (intro, closing)."""
    for line in top_level(path.read_text(encoding="utf-8").split("\n"), divs=False):
        m = HEADING.match(line)
        if m:
            return int(m.group(1)), m.group(2), m.group(4) or ""
    return None


def top_level(lines, divs=True):
    """The lines outside code blocks (and, if divs, outside fenced divs)."""
    fence, depth = None, 0
    for line in lines:
        if fence:
            if line.strip().startswith(fence):
                fence = None
            continue
        m = re.match(r"^\s*(`{3,}|~{3,})", line)
        if m:
            fence = m.group(1)
            continue
        d = re.match(r"^(:{3,})\s*(.*)$", line)
        if d:
            depth += 1 if d.group(2).strip() else -1
            continue
        if depth == 0 or not divs:
            yield line


def attribute(attrs: str, key: str):
    m = re.search(rf'\b{key}="([^"]*)"', attrs)
    return m.group(1) if m else None


def anchor(attrs: str):
    m = re.search(r"#([\w-]+)", attrs)
    return m.group(1) if m else None


def registry():
    """Parts, sections, titles and declared dependencies of all the lectures."""
    reg = {"parts": {}, "sections": {}}
    for deck in decks():
        p = int(deck.name[:2])
        header = deck.read_text(encoding="utf-8").split("\n---", 1)[0]
        sub = re.search(r'^subtitle:\s*"(.*)"', header, flags=re.M)
        reg["parts"][str(p)] = {"title": sub.group(1) if sub else deck.stem, "deck": deck.stem}
        for path in parts(deck):
            h = heading(path)
            if h is None:
                continue
            num, title, attrs = h
            reg["sections"][f"{p}.{num}"] = {
                "title": title, "deck": deck.stem, "anchor": anchor(attrs), "file": str(path.relative_to(SRC)),
                "requires": (attribute(attrs, "requires") or "").split(),
            }
    return reg


# ------------------------------------------------------------------------- code dependencies

CELL = re.compile(r"^```\{python\}\s*\n(.*?)^```\s*$", re.S | re.M)


def cells(text: str):
    """The source of the Python cells that run in some output (not `#| eval: false`)."""
    out = []
    for m in CELL.finditer(text):
        src = m.group(1)
        if re.search(r"^#\|\s*eval:\s*false", src, flags=re.M):
            continue
        out.append("\n".join(l for l in src.split("\n") if not l.lstrip().startswith(("%", "!"))))
    return out


def names(source: str):
    """(defined, imported, used) global names of a cell."""
    try:
        table = symtable.symtable(source, "cell", "exec")
    except SyntaxError:
        return set(), set(), set()
    defined, imported, used = set(), set(), set()
    for s in table.get_symbols():
        if s.is_imported() and not s.is_assigned():
            imported.add(s.get_name())
        if s.is_assigned() or s.is_imported() or s.is_namespace():
            defined.add(s.get_name())
        if s.is_referenced():
            used.add(s.get_name())

    def walk(t):
        for child in t.get_children():
            for s in child.get_symbols():
                if s.is_global() and s.is_referenced() and not s.is_declared_global():
                    used.add(s.get_name())
                if s.is_declared_global() and s.is_assigned():
                    defined.add(s.get_name())
            walk(child)
    walk(table)
    return defined, imported, used


def code_dependencies(deck: Path, imports=False):
    """For each part of a lecture, the parts whose names its code uses: {part: {other part: names}}.

    A part is "P.S", "intro" or "closing". Names bound by an import statement only count with
    imports=True: they are not a dependency on the content of a section, any part could import them.
    """
    p = int(deck.name[:2])
    owner, by_import = {}, set()                    # name -> last part that defined it
    deps = {}
    for path in parts(deck):
        h = heading(path)
        key = f"{p}.{h[0]}" if h else path.stem
        needs, mine = {}, set()
        for src in cells(path.read_text(encoding="utf-8")):
            defined, imported, used = names(src)
            for n in sorted(used - set(dir(builtins))):
                if n in owner and owner[n] != key and n not in mine and n not in defined and (n in by_import) == imports:
                    needs.setdefault(owner[n], set()).add(n)
            for n in defined:
                owner[n] = key
                mine.add(n)
                (by_import.add if n in imported else by_import.discard)(n)
        deps[key] = needs
    return deps


def prose_references(path: Path, p: int):
    """Backward references in the prose: 'Section N' of the same Part, 'Part N' of an earlier Part."""
    text = "\n".join(top_level(path.read_text(encoding="utf-8").split("\n"), divs=False))
    h = heading(path)
    refs = set()
    for m in re.finditer(r"\bSections? (\d+)(?:(?:,| and) (\d+))*", text):
        for n in re.findall(r"\d+", m.group(0)):
            if h and int(n) < h[0]:
                refs.add(f"{p}.{n}")
    for m in re.finditer(r"\bParts? (\d+)\b", text):
        if 0 < int(m.group(1)) < p:
            refs.add(m.group(1))
    return refs


def sort_ids(ids):
    return sorted(ids, key=lambda s: [int(x) for x in s.split(".")])


def closure(key, requires):
    """Everything a section builds on, directly or through the sections it requires."""
    seen, todo = set(), list(requires.get(key, []))
    while todo:
        r = todo.pop()
        if r not in seen:
            seen.add(r)
            todo.extend(requires.get(r, []))
    return seen


def reduce(req, requires):
    """Drop the requirements that another requirement already brings."""
    return [r for r in req if not any(r in closure(o, requires) or r.split(".")[0] in [o] for o in req if o != r and o not in closure(r, requires))]


def import_warnings():
    """Sections that use a module imported by another section rather than by the intro."""
    out = []
    for deck in decks():
        for key, needs in code_dependencies(deck, imports=True).items():
            for other, used in needs.items():
                if other != "intro":
                    out.append(f"{key} uses {', '.join(sorted(used))}, imported in {other}: import in the intro to make it independent")
    return out


def check():
    """Errors: code dependencies that a section does not declare, or requirements that do not exist."""
    reg = registry()
    errors = []
    for deck in decks():
        p = int(deck.name[:2])
        for key, needs in code_dependencies(deck).items():
            if key in ("intro", "closing"):
                for other, used in needs.items():
                    if key == "intro":
                        errors.append(f"{deck.stem}/intro uses {', '.join(sorted(used))} from {other}")
                continue
            declared = closure(key, {k: v["requires"] for k, v in reg["sections"].items()})
            for other, used in needs.items():
                if other == "intro":
                    continue
                if other not in declared:
                    errors.append(f"{key} uses {', '.join(sorted(used)[:6])}{' ...' if len(used) > 6 else ''} "
                                  f"from {other} ({reg['sections'][other]['title']}): add it to requires")
    for key, s in reg["sections"].items():
        for r in s["requires"]:
            if r not in reg["sections"] and r not in reg["parts"]:
                errors.append(f"{key} requires {r}, which does not exist")
    return errors


def suggest():
    """The `requires` each section should declare: code dependencies and backward references."""
    out = {}
    for deck in decks():
        p = int(deck.name[:2])
        code = code_dependencies(deck)
        for path in parts(deck):
            h = heading(path)
            if not h:
                continue
            key = f"{p}.{h[0]}"
            req = {k for k in code.get(key, {}) if k not in ("intro", "closing")} | prose_references(path, p)
            out[key] = (sort_ids(req), {k: sorted(v) for k, v in code.get(key, {}).items() if k != "intro"})
    return out


def write_requires():
    """Write the suggested `requires` (reduced) into the heading of every section."""
    sugg = {k: v[0] for k, v in suggest().items()}
    for key, req in sugg.items():
        req = sort_ids(reduce(req, sugg))
        path = SRC / registry()["sections"][key]["file"]
        lines = path.read_text(encoding="utf-8").split("\n")
        for i, line in enumerate(lines):
            m = HEADING.match(line)
            if m:
                attrs = re.sub(r'\s*requires="[^"]*"', "", m.group(4) or "").strip()
                attrs = (attrs + (f' requires="{" ".join(req)}"' if req else "")).strip()
                lines[i] = f"# {m.group(1)}. {m.group(2)}" + (f" {{{attrs}}}" if attrs else "")
                break
        path.write_text("\n".join(lines), encoding="utf-8")


def write_registry():
    reg = registry()
    (SRC / "sections.json").write_text(json.dumps(reg, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return reg


if __name__ == "__main__":
    if "--write-requires" in sys.argv:
        write_requires()
    if "--suggest" in sys.argv:
        for key, (req, code) in suggest().items():
            detail = "; ".join(f"{k}: {', '.join(v[:5])}{' ...' if len(v) > 5 else ''}" for k, v in code.items())
            print(f"{key:6} requires=\"{' '.join(req)}\"" + (f"   [code: {detail}]" if detail else ""))
        sys.exit()
    reg = write_registry()
    if "--graph" in sys.argv:
        for key in sort_ids(reg["sections"]):
            s = reg["sections"][key]
            print(f"{key:6} {s['title'][:45]:45} <- {' '.join(s['requires']) or '-'}")
    errors = check()
    if "--imports" in sys.argv:
        for w in import_warnings():
            print("note:", w)
    for e in errors:
        print("error:", e)
    print(f"{len(reg['sections'])} sections in {len(reg['parts'])} lectures, {len(errors)} errors")
    sys.exit(1 if errors else 0)
