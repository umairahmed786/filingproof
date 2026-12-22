"""Blocks -> named sections, using the headings the SEC requires."""
import re

from filingproof.config import SECTION_RULES

# "Item", a number, then a title that starts with a capital letter or "[".
# So "Item 7" alone and "Item 1A of our Form 10-K" are both rejected.
HEADING = re.compile(r"(?:Item|ITEM)\s*(\d+[A-Ca-c]?)\b\s*[.:]?\s*[-–—]?\s*([A-Z\[].*)")


def find_section(text, form):
    """Return a section name, or None if this line is not a known heading."""
    match = HEADING.fullmatch(text)
    if not match or len(text) > 200 or text[-1].isdigit():  # digit = contents page
        return None
    item, title = match.group(1).upper(), match.group(2).lower()
    for rule_item, words, name in SECTION_RULES[form]:
        if item == rule_item and words in title:
            return name
    return None


def size(blocks):
    return sum(len(b.text) for b in blocks)


def split_sections(blocks, form):
    """Put every block in exactly one section, so that no text is lost."""
    sections = {}
    current = "cover"  # everything before the first heading
    for block in blocks:
        if not block.is_table:
            current = find_section(block.text, form) or current
        sections.setdefault(current, []).append(block)

    # Nvidia's Item 8 only says "see Item 15", so move Item 15 into it
    if (form == "10-K" and "exhibits" in sections
            and size(sections.get("financial_statements", [])) < 2000 < size(sections["exhibits"])):
        sections.setdefault("financial_statements", []).extend(sections.pop("exhibits"))
    return sections