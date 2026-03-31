from pathlib import Path

from tl_pipeline.parsers.letter_page import parse_letter_page


def test_parse_real_letter_fixture() -> None:
    fixture_path = Path(__file__).parent / "fixtures" / "letter_1.html"
    html = fixture_path.read_text(encoding="utf-8")
    record = parse_letter_page(
        html=html,
        source_url="https://en.tchaikovsky-research.net/pages/Letter_1",
        raw_html_path=str(fixture_path),
        base_url="https://en.tchaikovsky-research.net",
    )
    assert record.source_letter_no == "1"
    assert record.date_raw == "summer 1848"
    assert record.addressee_names == ["Yelizaveta Schobert", "Vasily Schobert"]
    assert record.original_language == "French"
    assert record.translation_text is not None
    assert "My dear Aunt" in record.translation_text
