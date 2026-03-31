import re

from tl_pipeline.http import safe_cache_filename


WINDOWS_INVALID_FILENAME_CHARS = '<>:"/\\|?*'


def test_safe_cache_filename_handles_category_pagination_url() -> None:
    url = (
        "https://en.tchaikovsky-research.net/"
        "index.php?title=Category:Correspondents&pagefrom=Laroche%2C+Herman%0AHerman+Laroche#mw-pages"
    )
    filename = safe_cache_filename(url)
    assert filename.endswith(".html")
    assert filename.startswith("category_correspondents_")
    assert re.fullmatch(r"[A-Za-z0-9._-]+\.html", filename)
    assert not any(char in filename for char in WINDOWS_INVALID_FILENAME_CHARS)


def test_safe_cache_filename_decodes_percent_encoding_and_spaces() -> None:
    url = "https://en.tchaikovsky-research.net/pages/List_of_Tchaikovsky%27s_Letters_(1848)"
    filename = safe_cache_filename(url)
    assert filename.endswith(".html")
    assert filename.startswith("list_of_tchaikovsky_s_letters_1848_")


def test_safe_cache_filename_ignores_fragment_and_query_in_slug() -> None:
    url_a = "https://example.com/index.php?title=Letter:123#section-a"
    url_b = "https://example.com/index.php?title=Letter:123#section-b"
    file_a = safe_cache_filename(url_a)
    file_b = safe_cache_filename(url_b)
    assert file_a.startswith("letter_123_")
    assert file_b.startswith("letter_123_")
    assert file_a != file_b


def test_safe_cache_filename_is_trimmed_for_long_values() -> None:
    long_title = "Category:" + ("Very Long Value " * 20)
    url = f"https://example.com/index.php?title={long_title}"
    filename = safe_cache_filename(url)
    assert len(filename) <= 98
    assert filename.endswith(".html")
    assert not any(char in filename for char in WINDOWS_INVALID_FILENAME_CHARS)
