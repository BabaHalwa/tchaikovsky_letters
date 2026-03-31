from tl_pipeline.normalize.names import normalize_recipient_list, normalize_recipient_name


def test_normalize_recipient_name_collapses_whitespace() -> None:
    assert normalize_recipient_name("  Yelizaveta   Schobert ") == "Yelizaveta Schobert"


def test_normalize_recipient_list_deduplicates() -> None:
    assert normalize_recipient_list([" Yelizaveta Schobert ", "Yelizaveta Schobert"]) == ["Yelizaveta Schobert"]
