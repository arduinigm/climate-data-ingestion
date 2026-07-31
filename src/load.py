"""Load step of the climate data pipeline.
 
Persists the transformed DataFrame to disk as a Parquet file.
"""

import pandas as pd
from pathlib import Path
from loguru import logger

def save_to_parquet(df: pd.DataFrame, output_path: str | Path) -> None:
    """Save a DataFrame to a Parquet file.
 
    Creates any missing parent directories before writing and logs basic
    information about the resulting file.
 
    Args:
        df: DataFrame to persist.
        output_path: Destination path for the Parquet file. Parent
            directories are created automatically if they do not exist.
 
    Returns:
        None.
    """
    logger.info("Loading data")
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, engine='pyarrow', index=False)

    logger.success(f"Data saved to {path}")
    logger.info(f"File size: {path.stat().st_size / 1024:.2f} KB")
    logger.info(f"Rows: {len(df)}, Columns: {len(df.columns)}")