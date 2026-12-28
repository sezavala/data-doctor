from pathlib import Path

from collections.abc import Iterator
import pyarrow as pa
import pyarrow.parquet as pq


def discover_parquet_files(directory: Path) -> list[Path]:
    """Recursively discover Parquet files in deterministic order."""

    if not directory.is_dir():
        raise FileNotFoundError(f"Directory not found: {directory}")

    files = sorted(path for path in directory.rglob("*.parquet") if path.is_file())

    if not files:
        raise FileNotFoundError(f"No Parquet files found in {directory}")

    return files


def load_batches(directory: Path, batch_size: int = 1024) -> Iterator[pa.RecordBatch]:
    """Yield up to batch_size rows at a time from each Parquet file."""
    if batch_size <= 0:
        raise ValueError("Batch size must be a positive integer.")
    
    files = discover_parquet_files(directory)

    for file in files:
        with pq.ParquetFile(file) as parquet_file:
            for batch in parquet_file.iter_batches(batch_size=batch_size):
                yield batch
