import pyarrow as pa
import pytest

from validation.timestamps import (
    detect_missing_timestamps,
    detect_out_of_order_timestamps,
    detect_duplicate_timestamps,
)


@pytest.mark.parametrize(
    "indices, timestamps, expected",
    [
        pytest.param([1, 2, 3], [0.0, 0.1, 0.2], [], id="valid"),
        pytest.param([1, 2, 3], [0.0, None, 0.2], [2], id="null"),
        pytest.param([1, 2, 3], [0.0, float("nan"), 0.2], [2], id="nan"),
        pytest.param([1, 2, 3], [0.0, None, float("nan")], [2, 3], id="mixed"),
        pytest.param([], [], [], id="empty"),
        pytest.param([1, 2, 4], [0.0, None, float("nan")], [2, 4], id="nonconsecutive"),
    ],
)
def test_detect_missing_timestamps(indices, timestamps, expected):
    batch = pa.record_batch({
        "index": pa.array(indices, type=pa.int64()),
        "timestamp": pa.array(timestamps, type=pa.float32()),
    })

    assert detect_missing_timestamps(batch) == expected


@pytest.mark.parametrize(
    "timestamps, episodes, expected",
    [
        pytest.param([], [], [], id="empty"),
        pytest.param([0.1], [0], [], id="single"),
        pytest.param([0.1, 0.1, 0.2], [0, 0, 0], [], id="equal-or-increasing"),
        pytest.param([0.2, 0.0, 0.1], [0, 1, 1], [], id="episode-reset"),
        pytest.param([0.3, 0.2, 0.0, 0.4, 0.1], [0, 0, 1, 1, 1], [12, 18], id="reversals"),
        pytest.param([0.3, None, 0.2, float("nan"), 0.1], [0] * 5, [], id="missing"),
    ],
)
def test_detect_out_of_order_timestamps(timestamps, episodes, expected):
    indices = [10 + 2 * i for i in range(len(timestamps))]
    batch = pa.record_batch({
        "index": pa.array(indices, type=pa.int64()),
        "episode_index": pa.array(episodes, type=pa.int64()),
        "timestamp": pa.array(timestamps, type=pa.float32()),
    })

    assert detect_out_of_order_timestamps(batch) == expected

@pytest.mark.parametrize(
    "timestamps, episodes, expected",
    [
        pytest.param([], [], [], id="empty"),
        pytest.param([0.1], [0], [], id="single"),
        pytest.param([0.1, 0.1], [0, 0], [12], id="duplicate"),
        pytest.param([0.1, 0.1, 0.1], [0, 0, 0], [12, 14], id="multiple-duplicates"),
        pytest.param([0.1, 0.1], [0, 1], [], id="equal-across-episodes"),
        pytest.param([None, None], [0, 0], [], id="adjacent-nulls"),
        pytest.param([float("nan"), float("nan")], [0, 0], [], id="adjacent-nans"),
        pytest.param([0.1, 0.2, 0.3], [0, 0, 0], [], id="increasing"),
        pytest.param([0.1, 0.2, 0.1], [0, 0, 0], [], id="non-adjacent"),
        pytest.param([0.1, 0.2, 0.2], [0, 0, 0], [14], id="adjacent"),
        pytest.param([0.1, 0.2, 0.1, 0.2, 0.2], [0, 0, 1, 1, 1], [18], id="episode-reset")
    ],
)
def test_detect_duplicate_timestamps(timestamps, episodes, expected):
    indices = [10 + 2 * i for i in range(len(timestamps))]
    batch = pa.record_batch({
        "index": pa.array(indices, type=pa.int64()),
        "episode_index": pa.array(episodes, type=pa.int64()),
        "timestamp": pa.array(timestamps, type=pa.float32()),
    })

    assert detect_duplicate_timestamps(batch) == expected