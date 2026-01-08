"""Build a self-contained, file:// friendly workbench from small JSON cases."""

import argparse
import json
from pathlib import Path

from rift import LimitExceeded

from .atlas import atlas
from .case import Case


def render(cases):
    ui = Path(__file__).with_name("ui")
    views = [atlas(c) for c in cases]
    if not views:
        raise ValueError("choose at least one case")
    payload = json.dumps(views, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    # A title or prompt must never close the inert JSON script tag.
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    files = ("index.html", "style.css", "session.js", "sonar.js", "app.js")
    html, css, session, sonar, app = [(ui / name).read_text("utf-8") for name in files]
    return (html.replace("/*STYLE*/", css).replace("/*SESSION*/", session)
            .replace("/*APP*/", sonar + "\n" + app).replace("/*DATA*/", payload))


def main():
    parser = argparse.ArgumentParser(description="Build a local ABYSS HTML workbench")
    parser.add_argument("cases", type=Path, nargs="+")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.out.suffix.lower() != ".html":
            raise ValueError("expected an .html destination")
        html = render([Case.load(p) for p in args.cases])
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(html, encoding="utf-8")
    except (ValueError, LimitExceeded, OSError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
