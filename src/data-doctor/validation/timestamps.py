import pyarrow as pa
import pyarrow.compute as pc
from collections.abc import Callable

def detect_missing_timestamps(batch: pa.RecordBatch) -> list[int]:
    """Identifies the indices of rows in the batch where the timestamp is missing (null or NaN)."""
    missing_mask = pc.is_null(batch["timestamp"], nan_is_null=True)
    affected_indices = pc.filter(batch["index"], missing_mask)
    return affected_indices.to_pylist()


def detect_out_of_order_timestamps(batch: pa.RecordBatch) -> list[int]:
    """Return global indices where time decreases between adjacent rows in one episode."""
    return _detect_timestamp_anomalies(batch, pc.less)

def detect_duplicate_timestamps(batch: pa.RecordBatch) -> list[int]:
    """Return global indices of duplicate timestamps."""
    return _detect_timestamp_anomalies(batch, pc.equal)
    
def _detect_timestamp_anomalies(batch: pa.RecordBatch, comparison: Callable[[pa.Array, pa.Array], pa.Array]) -> list[int]:
    """Helper function to detect timestamp anomalies."""
    if batch.num_rows < 2:
        return []
    
    ts = batch["timestamp"]
    episodes = batch["episode_index"]
    pairs = batch.num_rows - 1

    same_episode = pc.equal(episodes.slice(1), episodes.slice(0, pairs))
    timestamp_comparison = comparison(ts.slice(1), ts.slice(0, pairs))
    anomaly_mask = pc.and_(same_episode, timestamp_comparison)

    return pc.filter(batch["index"].slice(1), anomaly_mask).to_pylist()