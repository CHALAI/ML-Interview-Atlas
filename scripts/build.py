"""Compile the bilingual practice app into an offline, dependency-free HTML page."""
import argparse
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path

if __package__:
    from .lab import comparison
else:
    from lab import comparison

ROOT = Path(__file__).resolve().parents[1]
COMPANIES = ("apple", "google", "tiktok", "amazon")
TRACKS = {"coding", "ml", "systems", "research", "behavior"}


def notes(root):
    pairs = {}
    for company in COMPANIES:
        def filenames(base):
            return {p.name for p in (base / company).glob("[0-9][0-9]-*.md")}
        en = filenames(root / "interview/en")
        if en != filenames(root / "interview"):
            raise ValueError(f"Missing translation in {company}")
        for file in sorted(en):
            key = f"{company}-{file[:2]}"
            if key in pairs:
                raise ValueError(f"Duplicate note number {key}")
            pairs[key] = f"{company}/{file}"
    return pairs


def read_cards(root=ROOT):
    available = notes(root)
    cards = []
    for path in sorted((root / "practice/cards").glob("*.json")):
        for card in json.loads(path.read_text(encoding="utf-8")):
            key = card["id"]
            if key not in available:
                raise ValueError(f"Unknown or duplicate question {key}")
            if card["track"] not in TRACKS or type(card["minutes"]) is not int or not 3 <= card["minutes"] <= 12:
                raise ValueError(f"Invalid track or time in {key}")
            for language in ("en", "zh"):
                text = card[language]
                for field in ("title", "question", "hint", "answer", "follow"):
                    if not isinstance(text[field], str) or not text[field].strip():
                        raise ValueError(f"{key} is missing {language}.{field}")
                checks = text["checks"]
                if (not isinstance(checks, list) or len(checks) != 3 or
                        not all(isinstance(item, str) and item.strip() for item in checks) or len(set(checks)) != 3):
                    raise ValueError(f"Invalid rubric in {key}")
            cards.append({**card, "path": available.pop(key)})
    if available:
        raise ValueError(f"Missing practice prompts for {sorted(available)}")
    return cards


def csp(source):
    return "'sha256-" + b64encode(sha256(source.encode()).digest()).decode() + "'"


def render(cards, curve):
    def load(file):
        return (ROOT / "web" / file).read_text(encoding="utf-8")
    source = load("template.html")
    data = json.dumps(dict(cards=cards, curve=curve), ensure_ascii=False, separators=(",", ":"))
    data = data.replace("<", "\\u003c")
    css = load("atlas.css")
    scripts = [load("model.js"), load("app.js")]
    if "</style" in css.lower() or any("</script" in s.lower() for s in scripts):
        raise ValueError("Unexpected closing tag")
    # One pass. A prompt that resembles a marker must stay literal.
    slots = {"CSS_HASH": csp(css), "JS_HASH": " ".join(map(csp, scripts)), "CSS": css,
             "DATA": data, "JS": "\n".join(f"<script>{s}</script>" for s in scripts)}
    for key in slots:
        if source.count("@@" + key + "@@") != 1:
            raise ValueError(f"Expected exactly one {key} marker")
    import re
    return re.sub(r"@@([A-Z_]+)@@", lambda m: slots[m[1]], source)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    options = parser.parse_args()
    cards = read_cards()
    html = render(cards, comparison())
    output = options.destination
    output.mkdir(parents=True)
    (output / "index.html").write_text(html, encoding="utf-8", newline="\n")
    (output / ".nojekyll").touch()
    print(f"Built {len(cards)} bilingual exercises in {output}")
