from tl_pipeline.normalize.document_types import normalize_document_type


def test_normalize_document_type_letter() -> None:
    assert normalize_document_type("Letter 1 Letters with Translations") == "letter"


def test_normalize_document_type_visiting_card() -> None:
    assert normalize_document_type("note on visiting card") == "visiting_card_note"
