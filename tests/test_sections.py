from filingproof.ingestion.parsing import Block, clean_row
from filingproof.ingestion.sections import find_section, split_sections


def test_real_headings():
    assert find_section("Item 7. Management’s Discussion and Analysis of...", "10-K") == "mdna"
    assert find_section("ITEM 1A. RISK FACTORS", "10-K") == "risk_factors"


def test_same_item_number_in_10q():
    assert find_section("Item 1. Financial Statements", "10-Q") == "financial_statements"
    assert find_section("Item 1. Legal Proceedings", "10-Q") == "legal_proceedings"


def test_false_headings():
    assert find_section("Item 7", "10-K") is None                       # Microsoft page header
    assert find_section("Item 1A. Risk Factors 5", "10-K") is None      # contents page
    assert find_section("Item 1A of our Form 10-K lists risks.", "10-Q") is None


def test_table_cells_are_joined():
    row = ["Americas", "$", "198,083", "", "11", "%", "(4", ")", "%"]
    assert clean_row(row) == ["Americas", "$198,083", "11%", "(4)%"]


def test_no_text_is_lost():
    lines = ["Cover page", "Item 1. Business", "We sell chips.", "Item 4. Mine Safety Disclosures",
             "Not applicable.", "Item 7. See our other report.", "The end."]
    blocks = [Block(x) for x in lines]
    sections = split_sections(blocks, "10-K")
    assert sum(len(b) for b in sections.values()) == len(blocks)
    assert list(sections) == ["cover", "business", "mine_safety"]


def test_nvidia_statements_come_from_item_15():
    lines = ["Item 8. Financial Statements", "See Item 15.",
             "Item 9. Changes in and Disagreements with Accountants", "None.",
             "Item 15. Exhibit and Financial Statement Schedules", "Revenue table. " * 300]
    sections = split_sections([Block(x) for x in lines], "10-K")
    assert "Revenue table." in sections["financial_statements"][-1].text
    assert "exhibits" not in sections