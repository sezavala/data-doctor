import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from ingestion.loader import load_batches
from validation.pipeline import validate_batch, validate_batches


def make_batch(indices, frames, episodes, timestamps):
    return pa.record_batch({
        "index": pa.array(indices, type=pa.int64()),
        "frame_index": pa.array(frames, type=pa.int64()),
        "episode_index": pa.array(episodes, type=pa.int64()),
        "timestamp": pa.array(timestamps, type=pa.float32()),
    })


CLEAN = {
    "missing_timestamps": [],
    "out_of_order_timestamps": [],
    "duplicate_timestamps": [],
    "missing_frames": [],
}


def test_empty_batch():
    assert validate_batch(make_batch([], [], [], [])) == CLEAN


def test_empty_stream():
    assert validate_batches(iter(())) == CLEAN


@pytest.mark.parametrize(
    "frames, timestamps, anomalies",
    [
        pytest.param([1, 2, 3], [0.1, 0.2, 0.3], {}, id="valid"),
        pytest.param([1, 3, 4], [0.1, 0.2, 0.3], {"missing_frames": [11]}, id="gap"),
        pytest.param([1, 2, 3], [0.1, 0.2, 0.2], {"duplicate_timestamps": [12]}, id="duplicate"),
        pytest.param([1, 2, 3], [0.1, 0.3, 0.2], {"out_of_order_timestamps": [12]}, id="backwards"),
    ],
)
def test_same_results_across_batch_boundaries(frames, timestamps, anomalies):
    batch = make_batch([10, 11, 12], frames, [0, 0, 0], timestamps)
    expected = {**CLEAN, **anomalies}

    assert validate_batch(batch) == expected
    for split in (1, 2):
        assert validate_batches([batch.slice(0, split), batch.slice(split)]) == expected
    assert validate_batches(batch.slice(i, 1) for i in range(3)) == expected


@pytest.mark.parametrize("start_time", [0.0, 0.1], ids=["reset", "equal"])
def test_episode_change_at_boundary(start_time):
    previous = make_batch([10, 11], [0, 1], [0, 0], [0.0, 0.1])
    current = make_batch([12], [0], [1], [start_time])
    assert validate_batches([previous, current]) == CLEAN


@pytest.mark.parametrize("missing", [None, float("nan")], ids=["null", "nan"])
def test_missing_timestamp_counted_once_between_two_boundaries(missing):
    batch = make_batch([30, 31, 32], [0, 1, 2], [1, 1, 1], [0.0, missing, 0.2])
    result = validate_batches(batch.slice(i, 1) for i in range(3))
    assert result == {**CLEAN, "missing_timestamps": [31]}


def test_empty_intermediate_batch_preserves_previous_row():
    previous = make_batch([50], [1], [3], [0.1])
    empty = make_batch([], [], [], [])
    current = make_batch([51], [4], [3], [0.4])
    result = validate_batches([previous, empty, current])
    assert result == {**CLEAN, "missing_frames": [51]}


@pytest.mark.parametrize("batch_size", [1, 2, 3, 4, 8])
def test_parquet_pipeline_is_batch_size_invariant(tmp_path, batch_size):
    batch = make_batch(
        [100, 101, 102, 103, 104, 105, 106, 107],
        [0, 1, 4, 5, 6, 0, 1, 3],
        [0, 0, 0, 0, 0, 1, 1, 1],
        [0.0, 0.1, 0.1, None, 0.6, 0.0, 0.2, 0.1],
    )
    # The first gap and duplicate straddle the two files.
    table = pa.Table.from_batches([batch])
    pq.write_table(table.slice(0, 2), tmp_path / "part-0.parquet")
    pq.write_table(table.slice(2), tmp_path / "part-1.parquet")

    expected = {
        "missing_timestamps": [103],
        "out_of_order_timestamps": [107],
        "duplicate_timestamps": [102],
        "missing_frames": [102, 107],
    }
    assert validate_batches([batch]) == expected
    batches = list(load_batches(tmp_path, batch_size))
    assert len(batches) >= 2
    assert validate_batches(iter(batches)) == expected
