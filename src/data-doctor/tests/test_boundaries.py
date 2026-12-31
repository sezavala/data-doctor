import pyarrow as pa
import pytest

from validation.boundaries import create_boundary_batch


def make_batch(indices, frames, episodes, timestamps):
    return pa.record_batch({
        "index": pa.array(indices, type=pa.int64()),
        "frame_index": pa.array(frames, type=pa.int64()),
        "episode_index": pa.array(episodes, type=pa.int64()),
        "timestamp": pa.array(timestamps, type=pa.float32()),
    })


@pytest.mark.parametrize(
    "previous, current, expected",
    [
        pytest.param(
            make_batch([], [], [], []),
            make_batch([2, 3], [5, 6], [0, 0], [0.5, 0.6]),
            make_batch([], [], [], []),
            id="empty_prev"
        ),
        pytest.param(
            make_batch([2, 3], [5, 6], [0, 0], [0.5, 0.6]),
            make_batch([], [], [], []),
            make_batch([], [], [], []),
            id="empty_current"
        ),
        pytest.param(
            make_batch([], [], [], []),
            make_batch([], [], [], []),
            make_batch([], [], [], []),
            id="both_empty"
        ),
        pytest.param(
            make_batch([0, 1], [0, 1], [0, 0], [0.0, 0.1]),
            make_batch([2, 3], [5, 6], [0, 0], [0.5, 0.6]),
            make_batch([1, 2], [1, 5], [0, 0], [0.1, 0.5]),
            id="simple_case"
        )
    ]
)
def test_boundary_batch(previous, current, expected):
    result = create_boundary_batch(previous, current)
    assert result.equals(expected)


def test_different_schemas():
    previous = make_batch([0, 1], [0, 1], [0, 0], [0.0, 0.1])
    current = make_batch([2, 3], [5, 6], [0, 0], [0.5, 0.6])
    current = current.select(["index", "episode_index", "timestamp"])

    with pytest.raises(ValueError, match="Batch schemas must match"):
        create_boundary_batch(previous, current)
