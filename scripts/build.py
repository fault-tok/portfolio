"""Build the portfolio pages for both targets.

The editable sources live in src/ and reference screenshots as ../img/<name>,
so they open in a browser as-is. They are HTML *fragments*: they start at
<title> with no doctype, <head> or <body>, because the Artifact host supplies
that shell. Two targets need two different treatments.

    python scripts/build.py                 # artifact fragments, images inlined
    python scripts/build.py --standalone DIR  # standalone documents for a web host

artifact mode
    A published Artifact cannot load anything from another host (its CSP blocks
    it), so every <img src="img/..."> becomes a data URI and the fragment is
    written to the PORTFOLIO root as portfolio-{en,th}.html.

standalone mode
    A plain web host has no CSP problem and no shell, so the fragment is wrapped
    in a real document (doctype, lang, charset, viewport) and images stay as
    files — one shared 540 KB of screenshots instead of 1.5 MB inlined twice.
    Written to DIR as en.html and th.html.

Run from the PORTFOLIO folder.
"""

import base64
import io
import mimetypes
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
PAGES = {"portfolio-en.html": "en", "portfolio-th.html": "th"}

IMG_REF = re.compile(r'src="(?:\.\./)?(img/[^"]+)"')

# <a class="lang-a" href="https://…" data-lang-link="th"> -> href="th.html"
LANG_LINK = re.compile(r'(href=)"[^"]*"(?=[^>]*data-lang-link="(en|th)")')

# the sources put everything the document head needs before the stylesheet and
# everything the reader sees after it, so </style> is a reliable split point
HEAD_END = "</style>"

DOC = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{head}
</head>
<body>
{body}
</body>
</html>
"""


def read_source(page_name):
    src = SRC / page_name
    if not src.exists():
        print(f"  skip {page_name} (no source)")
        return None
    return io.open(src, encoding="utf-8").read()


def build_artifact(page_name, html):
    """Inline every screenshot and write the fragment the Artifact host wraps."""
    used = []

    def repl(match):
        rel = match.group(1)
        path = ROOT / rel
        if not path.exists():
            raise SystemExit(f"missing image: {rel} (referenced by {page_name})")
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        used.append(rel)
        return f'src="data:{mime};base64,{base64.b64encode(path.read_bytes()).decode("ascii")}"'

    out_html = IMG_REF.sub(repl, html)
    out = ROOT / page_name
    io.open(out, "w", encoding="utf-8", newline="\n").write(out_html)

    kb = len(out_html.encode("utf-8")) / 1024
    print(f"  {page_name}: {len(used)} image(s) inlined, {kb:.0f} KB")
    if kb > 15000:
        print("  WARNING: approaching the 16 MB artifact limit")
    return out


def build_standalone(page_name, html, lang, out_dir):
    """Wrap the fragment in a real document and keep images as files."""
    if HEAD_END not in html:
        raise SystemExit(f"{page_name}: no {HEAD_END} to split on")
    cut = html.index(HEAD_END) + len(HEAD_END)
    head, body = html[:cut].strip(), html[cut:].strip()

    # the sources sit one level down from the images; a served page does not
    body = body.replace('src="../img/', 'src="img/')
    if "../img/" in body:
        raise SystemExit(f"{page_name}: an image path survived the rewrite")

    # the sources point the language switch at the private artifact of the other
    # language. On a public host those links are both wrong and private, so aim
    # them at the sibling page instead. data-lang-link names the target.
    body, swapped = LANG_LINK.subn(lambda m: f'{m.group(1)}"{m.group(2)}.html"', body)
    if swapped != 1:
        raise SystemExit(f"{page_name}: expected 1 language link, rewrote {swapped}")

    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{lang}.html"
    io.open(out, "w", encoding="utf-8", newline="\n").write(
        DOC.format(lang=lang, head=head, body=body)
    )
    kb = out.stat().st_size / 1024
    print(f"  {out.name}: standalone document, images referenced, {kb:.0f} KB")
    return out


def main(argv):
    standalone_dir = None
    if "--standalone" in argv:
        i = argv.index("--standalone")
        if i + 1 >= len(argv):
            sys.exit("--standalone needs an output directory")
        standalone_dir = pathlib.Path(argv[i + 1])
        if not standalone_dir.is_absolute():
            standalone_dir = ROOT / standalone_dir

    if standalone_dir:
        print(f"[build] standalone documents -> {standalone_dir}")
    else:
        print("[build] artifact fragments, inlining images")

    built = []
    for page_name, lang in PAGES.items():
        html = read_source(page_name)
        if html is None:
            continue
        if standalone_dir:
            built.append(build_standalone(page_name, html, lang, standalone_dir))
        else:
            built.append(build_artifact(page_name, html))

    if not built:
        sys.exit("nothing built")

    if standalone_dir:
        print("[build] done — serve the standalone directory, images and all")
    else:
        print("[build] done — publish the files in the PORTFOLIO root, not src/")


if __name__ == "__main__":
    main(sys.argv[1:])
