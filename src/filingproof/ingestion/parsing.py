"""HTML report -> ordered list of blocks (a paragraph or a table)."""
import re
import warnings
from dataclasses import dataclass

from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

NUMBER = re.compile(r"\$?\s*\(?[\d,.]+\)?\s*%?")
MARKER = re.compile(r"@@TABLE(\d+)@@")
# Page numbers and page headers, which carry no information
NOISE = re.compile(
    r"\d+|table of contents|part [iv]+(, [iv]+)*|item\s*\d+[a-c]?(, \d+[a-c]?)*"
    r"|.{0,60}form 10-[kq] \| \d+",
    re.IGNORECASE,
)


@dataclass
class Block:
    text: str
    is_table: bool = False


def clean(text):
    return " ".join(text.split())


def clean_row(cells):
    """['Americas', '$', '198,083', '11', '%'] -> ['Americas', '$198,083', '11%']"""
    row = []
    for cell in cells:
        if not cell:
            continue
        if row and (cell in {"%", ")", ")%", ") %"} or row[-1] == "$"):
            row[-1] += cell.replace(" ", "")
        else:
            row.append(cell)
    return row


def read_table(table):
    """Return (text, is_data). Tables used only for layout are not data."""
    raw = [[clean(c.get_text(" ")) for c in tr.find_all(["td", "th"])]
           for tr in table.find_all("tr")]
    raw = [cells for cells in raw if any(cells)]
    numbers = sum(bool(NUMBER.fullmatch(c)) for cells in raw for c in cells)
    if numbers < 4:
        return "\n".join(" ".join(c for c in cells if c) for cells in raw), False

    has_labels = any(cells[0] for cells in raw)
    lines = []
    for cells in raw:
        row = clean_row(cells)
        if has_labels and not cells[0]:
            row.insert(0, "-")  # keeps header years above the right columns
        lines.append(" | ".join(row))
    return "\n".join(lines), True


def parse_html(html):
    soup = BeautifulSoup(html, "lxml")
    for hidden in soup.find_all("ix:header"):  # invisible XBRL data
        hidden.decompose()

    tables = []
    for table in soup.find_all("table"):
        if table.find_parent("table"):  # already read with its outer table
            continue
        text, is_data = read_table(table)
        if is_data:
            tables.append(text)
            text = f"@@TABLE{len(tables) - 1}@@"
        table.replace_with(f"\n{text}\n")

    for tag in soup.find_all(["div", "p", "br", "li", "h1", "h2", "h3", "h4"]):
        tag.insert_before("\n")
        tag.insert_after("\n")

    blocks = []
    for line in soup.get_text().split("\n"):
        line = clean(line)
        marker = MARKER.fullmatch(line)
        if marker:
            blocks.append(Block(tables[int(marker.group(1))], is_table=True))
        elif line and not NOISE.fullmatch(line):
            blocks.append(Block(line))
    return blocks