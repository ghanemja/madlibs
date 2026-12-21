#!/usr/bin/env python3
"""Build the Claude artifact version of Doodle Libs from index.html.

The artifact host wraps a page in its own <html>/<head>/<body>, so this keeps
only what goes inside: the title, the search description, fonts, styles, the
body markup and the scripts. The CSS, JS and data files are published next to
the page under the same relative paths (see FILES), so nothing is duplicated.

    python3 tools/make_artifact.py out/doodle-libs-artifact.html
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ['css/style.css'] + sorted(f'js/{p.name}' for p in (ROOT / 'js').glob('*.js')) + \
        ['data/funlibs.js', 'data/ai_fills.js', 'data/skill_opt.js']

SEARCH = ('Doodle Libs: Mad Libs that draw themselves. Fill in the blanks with your own words and a '
          'hand-drawn stick-figure cartoon acts out each one as it comes in. Includes a Mad Libs Turing '
          'test (guess whether a person or an AI filled in a story, using real research data) and a data '
          'page comparing human and AI word choices. A word game, fill-in-the-blank story maker and '
          'animated cartoon toy.')

# respect the phone's safe areas on the two bands that hold the page's side gutters
EXTRA_CSS = """<style>
.top, main { padding-left: max(24px, env(safe-area-inset-left, 0px)); padding-right: max(24px, env(safe-area-inset-right, 0px)); }
@media (max-width: 600px) { .top, main { padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); } }
</style>"""


def build() -> str:
    src = (ROOT / 'index.html').read_text()
    title = re.search(r'<title>.*?</title>', src, re.S).group(0)
    head = re.search(r'<head>(.*?)</head>', src, re.S).group(1)
    links = '\n'.join(re.findall(r'<link [^>]*(?:fonts\.googleapis\.com/css2|css/style\.css)[^>]*>', head))
    body = re.search(r'<body>(.*?)</body>', src, re.S).group(1)
    for f in FILES:  # every file the page loads must be published beside it
        if f.endswith('.js') and f not in body:
            raise SystemExit(f'{f} is listed for publishing but index.html does not load it')
    for ref in re.findall(r'src="([^"]+)"', body):
        if ref not in FILES:
            raise SystemExit(f'index.html loads {ref}, which is not in FILES')
    return f'''{title}
<meta name="claude:search" content="{SEARCH}">
<meta name="claude:viewport-fit-sides" content="cover">
{links}
{EXTRA_CSS}
{body.strip()}
'''


if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else 'doodle-libs-artifact.html')
    out.write_text(build())
    print(f'wrote {out}\nfiles to publish beside it:\n  ' + '\n  '.join(FILES))
