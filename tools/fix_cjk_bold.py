"""Fix CommonMark bold spans that break next to CJK punctuation.

GitHub renders `**做錯了也別擔心。**持續` literally, because a closing `**`
after punctuation must be followed by whitespace or punctuation. This moves
trailing punctuation outside the span (`**做錯了也別擔心**。持續`) and does the
same for leading punctuation, then reports anything it could not fix.

Usage: python3 tools/fix_cjk_bold.py chapters/*.md
"""
import re
import sys
import unicodedata

BOLD = re.compile(r"\*\*(?=\S)(.+?)(?<=\S)\*\*")


def is_punct(ch):
    return unicodedata.category(ch)[0] in "PS"


def is_space(ch):
    return ch == "" or ch.isspace()


def fix_line(line):
    out, pos = [], 0
    for m in BOLD.finditer(line):
        inner = m.group(1)
        before = line[m.start() - 1] if m.start() > 0 else ""
        after = line[m.end()] if m.end() < len(line) else ""
        lead = trail = ""
        # closing ** after punctuation needs whitespace/punct after it
        while inner and is_punct(inner[-1]) and not (is_space(after) or is_punct(after)) and inner[-1] not in "*_`)]>":
            trail = inner[-1] + trail
            inner = inner[:-1]
        # opening ** before punctuation needs whitespace/punct before it
        while inner and is_punct(inner[0]) and not (is_space(before) or is_punct(before)) and inner[0] not in "*_`[(<":
            lead += inner[0]
            inner = inner[1:]
        out.append(line[pos:m.start()])
        out.append(f"{lead}**{inner}**{trail}" if inner else m.group(0))
        pos = m.end()
    out.append(line[pos:])
    return "".join(out)


def check(line):
    bad = []
    for m in BOLD.finditer(line):
        inner = m.group(1)
        before = line[m.start() - 1] if m.start() > 0 else ""
        after = line[m.end()] if m.end() < len(line) else ""
        if is_punct(inner[-1]) and not (is_space(after) or is_punct(after)):
            bad.append(m.group(0))
        if is_punct(inner[0]) and not (is_space(before) or is_punct(before)):
            bad.append(m.group(0))
    if "****" in line:
        bad.append("adjacent bold spans (****): split them by hand")
    return bad


for path in sys.argv[1:]:
    lines = open(path, encoding="utf-8").read().split("\n")
    fixed = [fix_line(l) for l in lines]
    changed = sum(a != b for a, b in zip(lines, fixed))
    open(path, "w", encoding="utf-8").write("\n".join(fixed))
    left = [b for l in fixed for b in check(l)]
    print(f"{path}: fixed {changed} lines" + (f"; still broken: {left}" if left else ""))
