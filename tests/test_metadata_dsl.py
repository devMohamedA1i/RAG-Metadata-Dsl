import pytest

from rag_metadata_dsl import DslError, MetadataFilter


def test_parse_and_match():
    filt = MetadataFilter.parse("lang:py year>=2025")
    assert filt.matches({"lang": "py", "year": 2026}) is True
    assert filt.matches({"lang": "py", "year": 2020}) is False
    assert filt.matches({"lang": "go", "year": 2026}) is False


def test_in_and_contains():
    assert MetadataFilter.parse("tag:a,b").matches({"tag": "b"})
    assert MetadataFilter.parse("title:~wal").matches({"title": "SQLite WAL mode"})


def test_sql_compilation():
    clause, params = MetadataFilter.parse("lang:py year>=2025").to_sql()
    assert "json_extract" in clause
    assert params == ["py", 2025]


def test_invalid():
    with pytest.raises(DslError):
        MetadataFilter.parse("not a filter !!!")
