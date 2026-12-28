import pyarrow as pa
import pyarrow.compute as pc

def detect_missing_frames(batch: pa.RecordBatch) -> list[int]:
    """Return global indices of frames immediately following a gap."""
    if batch.num_rows < 2:
        return []

    frames = batch["frame_index"]
    episodes = batch["episode_index"]
    pairs = batch.num_rows - 1

    same_episode = pc.equal(episodes.slice(1), episodes.slice(0, pairs))
    frames_diff = pc.subtract(frames.slice(1), frames.slice(0, pairs))
    missing_frames = pc.greater(frames_diff, 1)
    anomaly_mask = pc.and_(same_episode, missing_frames)

    return pc.filter(batch["index"].slice(1), anomaly_mask).to_pylist()