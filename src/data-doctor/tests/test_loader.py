import sys

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from ingestion.loader import discover_parquet_files, load_batches


def test_missing_directory(tmp_path):
    missing_directory = tmp_path / "missing_directory"

    with pytest.raises(FileNotFoundError, match="Directory not found"):
        discover_parquet_files(missing_directory)


def test_empty_directory(tmp_path):
    with pytest.raises(FileNotFoundError, match="No Parquet files found in"):
        discover_parquet_files(tmp_path)


def test_discovers_recursively(tmp_path):
    nested_directory = tmp_path / "nested"
    nested_directory.mkdir()
    parquet_file = nested_directory / "file.parquet"
    parquet_file.touch()
    other_file = tmp_path / "a.parquet"
    other_file.touch()
    (tmp_path / "notes.txt").touch()
    (tmp_path / "folder.parquet").mkdir()

    discovered_files = discover_parquet_files(tmp_path)
    assert discovered_files == [other_file, parquet_file]


@pytest.mark.parametrize("invalid_size", [0, -1, -100, -sys.maxsize])
def test_invalid_batch_size(tmp_path, invalid_size):
    with pytest.raises(ValueError, match="Batch size must be a positive integer"):
        next(load_batches(tmp_path, batch_size=invalid_size))


def test_batch_size_two(tmp_path):
    table = pa.table({"column1": [1, 2, 3, 4, 5]})
    pq.write_table(table, tmp_path / "file.parquet")

    batches = list(load_batches(tmp_path, batch_size=2))

    assert [batch.num_rows for batch in batches] == [2, 2, 1]
    assert pa.Table.from_batches(batches).equals(table)
