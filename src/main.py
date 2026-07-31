"""Entry point for the climate data pipeline.
 
Orchestrates the full ETL flow: extract weather data from the Open-Meteo
API, transform it into a clean tabular format, and load it to a Parquet file.
"""

from loguru import logger
from src.config import load_config
from src.extract import extract_weather_data
from src.transform import transform_weather_data
from src.load import save_to_parquet
from pathlib import Path

def main():
    """Run the end-to-end ETL pipeline.
 
    Loads configuration, extracts raw weather data, transforms it and writes
    the result to the configured output path. The pipeline is aborted early
    if extraction fails or returns an empty dataset.
 
    Returns:
        None.
    """
    logger.info("Starting Weather Data Pipeline (ETL)")

    config = load_config()
    logger.info(f"Target city: {config['geocoding']['city']}")

    logger.info("Step 1/3: Extracting data...") 
    df_raw, location = extract_weather_data(config)

    if df_raw is None or df_raw.empty:
        logger.error("Extraction failed or returned empty data. Pipeline aborted.")
        return

    logger.info("Step 2/3: Transforming data...")
    df_transformed = transform_weather_data(df_raw, location)

    logger.info("Step 3/3: Loading data...")
    output_dir = config['paths']['processed_data']
    output_file = config['paths']['output_file']
    output_path = Path(output_dir) / output_file

    save_to_parquet(df_transformed, output_path)

    logger.success("Pipeline completed successfully!")

if __name__ == "__main__":
    main()