from collections.abc import Iterable

import pyarrow as pa

from .boundaries import create_boundary_batch
from .frames import detect_missing_frames
from .timestamps import (
    detect_duplicate_timestamps,
    detect_missing_timestamps,
    detect_out_of_order_timestamps,
)


def _validate_pairs(batch: pa.RecordBatch) -> dict[str, list[int]]:
    """Run only checks that compare adjacent rows."""
    return {
        "out_of_order_timestamps": detect_out_of_order_timestamps(batch),
        "duplicate_timestamps": detect_duplicate_timestamps(batch),
        "missing_frames": detect_missing_frames(batch),
    }


def validate_batch(batch: pa.RecordBatch) -> dict[str, list[int]]:
    """Report timestamp and frame anomalies within one batch."""
    return {
        "missing_timestamps": detect_missing_timestamps(batch),
        **_validate_pairs(batch),
    }


def validate_batches(batches: Iterable[pa.RecordBatch]) -> dict[str, list[int]]:
    """Collect global indices in input order, including cross-batch anomalies."""
    results: dict[str, list[int]] = {
        "missing_timestamps": [],
        "out_of_order_timestamps": [],
        "duplicate_timestamps": [],
        "missing_frames": [],
    }

    previous_row = None
    for batch in batches:
        if batch.num_rows == 0:
            continue

        if previous_row is not None:
            boundary = create_boundary_batch(previous_row, batch)
            for key, indices in _validate_pairs(boundary).items():
                results[key].extend(indices)

        for key, indices in validate_batch(batch).items():
            results[key].extend(indices)

        # Copy one row rather than keeping the full batch alive through a slice.
        previous_row = batch.take([batch.num_rows - 1])

    return results
