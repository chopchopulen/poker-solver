"""Fill numbers from results/*.json into the written docs, so none is ever typed by hand.
Usage: python -m scripts.build_docs   (docs/src/NAME.md -> NAME.md; README gets docs/src/README_section.md)

In a source file, {{file/key/key|format}} is a number. List items: an index, or field=value to pick a row.
Formats are Python's (.2f, .1e, +.3f, d); prefix "x100 " multiplies first; "pm " prints mean ± standard error."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- RUN2_START -->", "<!-- RUN2_END -->"


def load():
    return {p.stem: json.loads(p.read_text()) for p in sorted((ROOT / "results").glob("*.json"))}


def lookup(data, path):
    x = data
    for part in path.split("/"):
        if isinstance(x, list):
            if "=" in part:
                k, v = part.split("=")
                hits = [r for r in x if str(r[k]) == v]
                if len(hits) != 1:
                    raise KeyError(f"{path}: {len(hits)} rows match {part}")
                x = hits[0]
            else:
                x = x[int(part)]
        else:
            if part not in x:
                raise KeyError(f"{path}: no {part!r}")
            x = x[part]
    return x


def show(x, fmt):
    scale = 1
    if m := re.match(r"x(-?[\d.]+) ", fmt):
        scale, fmt = float(m.group(1)), fmt[m.end():]
    if fmt.startswith("pm "):
        fmt = fmt[3:]
        return f"{x['mean'] * scale:{fmt}} ± {x['se'] * abs(scale):{fmt.lstrip('+')}}"
    return f"{x * scale if scale != 1 else x:{fmt}}"


def render(text, data):
    return re.sub(r"\{\{([^|}]+)\|([^}]+)\}\}", lambda m: show(lookup(data, m.group(1)), m.group(2)), text)


def main():
    data = load()
    for src in sorted((ROOT / "docs" / "src").glob("*.md")):
        text = render(src.read_text(), data)
        if src.stem == "README_section":
            dest = ROOT / "README.md"
            old = dest.read_text()
            text = old[:old.index(START) + len(START)] + "\n" + text + old[old.index(END):]
        else:
            dest = ROOT / src.name
            text = f"<!-- Generated from docs/src/{src.name} by scripts/build_docs.py. Edit the source, not this file. -->\n" + text
        dest.write_text(text)
        print("wrote", dest.relative_to(ROOT))


if __name__ == "__main__":
    main()
