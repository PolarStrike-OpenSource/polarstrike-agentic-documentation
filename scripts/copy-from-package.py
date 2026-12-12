#!/usr/bin/env python3
"""Copy the guides from the package into this space.

The text has one source: the `docs/` folder of the polarstrike-agentic repository. It is written so
that GitHub shows it well. This script writes the same text in the form this space uses: hints,
code titles, tabs, and the description at the top of each page.

    python scripts/copy-from-package.py                       # package in ../polarstrike-agentic
    python scripts/copy-from-package.py --package PATH
    python scripts/copy-from-package.py --check               # fail if a page differs

Never change a page here by hand. Change it in the package and copy it.
"""

from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HINTS = {"NOTE": "info", "TIP": "success", "WARNING": "warning", "CAUTION": "danger"}
OWN = {"scripts", "target", ".git", ".capture"}  # not pages


def slug(anchor: str) -> str:
    """The documentation site leaves underscores out of an anchor. GitHub keeps them."""
    return anchor.replace("_", "")


def pieces(text: str) -> list[tuple[bool, str]]:
    """The page cut into code blocks and everything else."""
    out, at = [], 0
    for block in re.finditer(r"^```[^\n]*\n.*?^```$", text, re.S | re.M):
        out += [(False, text[at:block.start()]), (True, block[0])]
        at = block.end()
    return out + [(False, text[at:])]


def hints(text: str) -> str:
    def one(found: re.Match) -> str:
        body = re.sub(r"^> ?", "", found[2], flags=re.M).strip("\n")
        return f'{{% hint style="{HINTS[found[1]]}" %}}\n{body}\n{{% endhint %}}\n'
    return re.sub(r"^> \[!(\w+)\]\n((?:>[^\n]*\n)+)", one, text, flags=re.M)


def to_space(text: str, published: str, updated: str) -> str:
    head = re.match(r"<!-- description: (.*?) -->\n<!-- tags: (.*?) -->\n\n", text)
    if not head:
        raise SystemExit("copy-from-package: a page does not begin with its description and tags")
    parts = pieces(text[head.end():])
    out = []
    for at, (is_code, part) in enumerate(parts):
        if is_code:
            part = re.sub(r"\A```rust,(?:ignore|no_run)\n", "```rust\n", part)
            title = re.search(r"(?:\A|\n)\*\*([^*\n]+)\*\*\n\n\Z", parts[at - 1][1]) if at else None
            if title and not re.search(r"<!-- tab: [^\n]* -->\n\Z", parts[at - 1][1][: title.start() + 1]):
                out[-1] = out[-1][: out[-1].rindex("**" + title[1] + "**")]
                part = f'{{% code title="{title[1]}" %}}\n{part}\n{{% endcode %}}'
        else:
            part = hints(part)
            part = re.sub(r"(\]\([^)\s]*#)([^)\s]+)\)", lambda m: m[1] + slug(m[2]) + ")" if "://" not in m[1] else m[0], part)
        out.append(part)
    body = "".join(out)
    body = re.sub(r"<!-- tab: ([^\n]*?) -->\n\*\*\1\*\*\n\n", r'{% tab title="\1" %}' + "\n", body)
    for marker, block in (("tabs", "tabs"), ("/tab", "endtab"), ("/tabs", "endtabs")):
        body = body.replace(f"<!-- {marker} -->", f"{{% {block} %}}")
    return (f'---\ndescription: "{head[1]}"\ntags: [{head[2]}]\n'
            f'publishedAt: "{published}"\nupdatedAt: "{updated}"\n---\n\n{body}')


def dates(page: Path) -> tuple[str, str]:
    found = re.findall(r'^(?:publishedAt|updatedAt): "([^"]+)"$', page.read_text(encoding="utf-8"), re.M) if page.is_file() else []
    today = datetime.date.today().isoformat()
    return (found[0], found[1]) if len(found) == 2 else (today, today)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--package", type=Path, default=ROOT.parent / "polarstrike-agentic")
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args()
    docs = options.package / "docs"
    if not (docs / "SUMMARY.md").is_file():
        raise SystemExit(f"copy-from-package: {docs} is not the docs folder of the package")
    today = datetime.date.today().isoformat()
    wanted = {page.relative_to(docs).as_posix(): page for page in sorted(docs.rglob("*.md"))}
    here = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*.md") if p.relative_to(ROOT).parts[0] not in OWN}
    changed = []
    for name, page in wanted.items():
        target, text = ROOT / name, page.read_text(encoding="utf-8")
        if name != "SUMMARY.md":
            published, updated = dates(target)
            now = to_space(text, published, updated)
            same = target.is_file() and target.read_text(encoding="utf-8") == now
            text = now if same else to_space(text, published, today)
        else:
            same = target.is_file() and target.read_text(encoding="utf-8") == text
        if not same:
            changed.append(name)
            if not options.check:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(text, encoding="utf-8", newline="\n")
    gone = sorted(here - set(wanted))
    if options.check:
        if changed or gone:
            raise SystemExit("copy-from-package: these pages differ from the package: " + ", ".join(changed + gone))
        print(f"{len(wanted)} pages match the package.")
        return
    for name in gone:
        (ROOT / name).unlink()
    print(f"{len(wanted)} pages, {len(changed)} changed, {len(gone)} removed.")


if __name__ == "__main__":
    main()
