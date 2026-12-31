import pyarrow as pa

def create_boundary_batch(previous_batch: pa.RecordBatch, current_batch: pa.RecordBatch) -> pa.RecordBatch:
    """Reconstruct combined RecordBatch using original schema."""
    if previous_batch.num_rows == 0 or current_batch.num_rows == 0:
        return previous_batch.slice(0, 0)

    if previous_batch.schema != current_batch.schema:
        raise ValueError("Batch schemas must match.")

    last_row = previous_batch.slice(previous_batch.num_rows - 1, 1)
    first_row = current_batch.slice(0, 1)

    combined_columns = [
        pa.concat_arrays([last, first])
        for last, first in zip(last_row.columns, first_row.columns)
    ]

    return pa.RecordBatch.from_arrays(combined_columns, schema=last_row.schema)
