"""Turn Quarto cross-references (@sec-...) into Markdown links.

A reference to a chapter that is translated in this repo links to the local
file; any other reference links to the English original on learninpublic.org.
Re-run after translating a new chapter: links to the original site are
switched to the local translation.

Usage: python3 tools/link_refs.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://learninpublic.org/chapters/"

# sec id -> (source file stem, English title)
SECTIONS = {
    "sec-career-beyond": ("careers-beyond-coding", "Beyond your Coding Career"),
    "sec-careers": ("careers-README", "Part I: Your Coding Career"),
    "sec-career-newbies": ("careers-newbies", "Code Newbies"),
    "sec-career-junior": ("careers-junior-dev", "Junior Developer"),
    "sec-career-jobhunt": ("careers-jobhunt", "The (First) Job Hunt"),
    "sec-junior-to-senior": ("careers-junior-to-senior", "From Junior to Senior"),
    "sec-career-senior": ("careers-senior-dev", "Senior Developer"),
    "sec-big-l-notation": ("concepts-big-l-notation", "Big L Notation"),
    "sec-luck-creation": ("concepts-luck-creation", "Luck Creation"),
    "sec-friendcatchers": ("concepts-friendcatchers", "Friendcatchers"),
    "sec-finale": ("finale", "The Operating System of You"),
    "sec-first-principles": ("principles-first-principles-thinking", "First Principles Thinking"),
    "sec-know-your-tools": ("principles-know-your-tools", "Know Your Tools"),
    "sec-good-enough": ("principles-good-enough", "Good Enough is Better than Best"),
    "sec-open-source-apps": ("principles-clone-open-source-apps", "Clone Open Source Apps"),
    "sec-platinum-rule": ("principles-platinum-rule", "The Platinum Rule"),
    "sec-open-source-knowledge": ("principles-open-source-your-knowledge", "Open Source Your Knowledge"),
    "sec-pick-up-what-they-put-down": ("principles-pick-up-what-they-put-down", "Pick Up What They Put Down"),
    "sec-specialize-in-the-new": ("principles-specialize-in-the-new", "Specialize in the New"),
    "sec-learn-in-public": ("principles-learn-in-public", "Learn in Public"),
    "sec-write-a-lot": ("principles-writing", "Write, A Lot"),
    "sec-spark-joy": ("principles-spark-joy", "Spark Joy"),
    "sec-learning-gears": ("strategy-learning-gears", "Learning Gears"),
    "sec-career-ladders": ("strategy-career-ladders", "Career Ladders"),
    "sec-strategy-intro": ("strategy-intro-strategy", "Intro to Strategy"),
    "sec-strategic-awareness": ("strategy-strategic-awareness", "Strategic Awareness"),
    "sec-profit-centers": ("strategy-profit-center-vs-cost-center", "Profit Centers vs Cost Centers"),
    "sec-specialist-or-generalist": ("strategy-specialist-or-generalist", "Specialist or Generalist?"),
    "sec-betting-on-tech": ("strategy-betting-on-tech", "Betting on Technologies"),
    "sec-strategy-tech": ("strategy-tech-strategy", "The Business of Software"),
    "sec-megatrends": ("strategy-megatrends", "Megatrends"),
    "sec-design-tips": ("tactics-design-tips", "Design for Developers in a Hurry"),
    "sec-mise-en-place-writing": ("tactics-mise-en-place-writing", "Mise en Place Writing"),
    "sec-conference-cfps": ("tactics-conference-cfps", "Conference CFPs"),
    "sec-learn-in-private": ("tactics-learn-in-private", "Learning in Private"),
    "sec-side-projects": ("tactics-side-projects", "Side Projects"),
    "sec-twitter-guide": ("tactics-twitter", "Developer's Guide to Twitter"),
    "sec-marketing-yourself": ("tactics-marketing-yourself", "Marketing Yourself"),
    "sec-lampshading": ("tactics-lampshading", "Lampshading"),
    "sec-negotiating": ("tactics-negotiation", "Negotiating"),
}

chapters = ROOT / "chapters"
local = {p.stem for p in chapters.glob("*.md")}


def target(stem):
    return f"./{stem}.md" if stem in local else f"{SITE}{stem}.html"


def title_of(stem, english):
    if stem not in local:
        return english
    first = next(l for l in (chapters / f"{stem}.md").read_text().splitlines() if l.startswith("# "))
    return first[2:].strip()


def replace_ref(m):
    stem, english = SECTIONS[m.group(1)]
    return f"[〈{title_of(stem, english)}〉]({target(stem)})"


site_link = re.compile(r"\[〈([^〉]+)〉\]\(" + re.escape(SITE) + r"([\w-]+)\.html\)")


def relink(m):
    stem = m.group(2)
    if stem not in local:
        return m.group(0)
    english = next(t for s, t in SECTIONS.values() if s == stem)
    return f"[〈{title_of(stem, english)}〉](./{stem}.md)"


for path in sorted(chapters.glob("*.md")):
    text = path.read_text()
    new = re.sub(r"@(sec-[a-z0-9-]+)", replace_ref, text)
    new = site_link.sub(relink, new)
    if new != text:
        path.write_text(new)
        print(f"updated {path.name}")
