from tl_pipeline.normalize.dates import normalize_date


def test_normalize_slash_date_uses_new_style_for_sorting() -> None:
    normalized = normalize_date("3/15 February 1878")
    assert normalized.old_style_date == "3"
    assert normalized.new_style_date == "15 February 1878"
    assert normalized.date_sort_start == "1878-02-15"
    assert normalized.year == 1878


def test_normalize_partial_season_date() -> None:
    normalized = normalize_date("summer 1848")
    assert normalized.date_sort_start == "1848-06-01"
    assert normalized.date_sort_end == "1848-08-31"
    assert normalized.year == 1848
