import pyarrow as pa
import pytest

from validation.frames import detect_missing_frames


@pytest.mark.parametrize(
    "indices, frames, episodes, expected",
    [
        pytest.param([0, 1, 2], [1, 2, 3], [0, 0, 0], [], id="no_missing_frames"),
        pytest.param([10, 11, 12], [1, 3, 4], [0, 0, 0], [11], id="gap_after_1"),
        pytest.param([10, 11, 12], [1, 2, 4], [0, 0, 0], [12], id="gap_after_2"),
        pytest.param([10, 11, 12], [1, 4, 5], [0, 1, 1], [], id="ignore_boundary_gap"),
        pytest.param([10, 11, 12], [1, 3, 5], [0, 0, 1], [11], id="gap_before_boundary"),
        pytest.param([], [], [], [], id="empty_input"),
    ],
)
def test_detect_missing_frames(indices, frames, episodes, expected):
    batch = pa.record_batch({
        "index": pa.array(indices, pa.int32()),
        "episode_index": pa.array(episodes, pa.int32()),
        "frame_index": pa.array(frames, pa.int32()),
    })
    assert detect_missing_frames(batch) == expected
