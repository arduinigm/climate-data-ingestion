"""Transformation step of the climate data pipeline.
 
Cleans and enriches the raw weather DataFrame: parses dates, renames the
long API column names into short, analysis-friendly ones, and adds derived
and metadata columns.
"""

import pandas as pd
from loguru import logger

def time_to_datetime(df: pd.DataFrame) -> pd.DataFrame:
    """Convert the ``time`` column to datetime dtype.
 
    Args:
        df: DataFrame containing a ``time`` column with date strings.
 
    Returns:
        A new DataFrame with ``time`` parsed as ``datetime64``.
    """
    df = df.copy()
    df['time']=pd.to_datetime(df['time'])
    logger.debug("Converted time column to datetime.")
    return df

def rename_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Rename Open-Meteo API columns to short, analysis-friendly names.
 
    Args:
        df: DataFrame with the original Open-Meteo daily variable names.
 
    Returns:
        A new DataFrame with renamed columns. Columns not present in the
        mapping are left unchanged.
    """
    df = df.copy()
    rename_map = {
        'temperature_2m_max': 'temp_max',
        'temperature_2m_min': 'temp_min',
        'temperature_2m_mean': 'temp_mean',
        'rain_sum': 'rain',
        'daylight_duration': 'daylight',
        'sunshine_duration': 'sunshine',
        'cloud_cover_mean': 'cloud_cover',
        'relative_humidity_2m_mean': 'humidity',
        'et0_fao_evapotranspiration_sum': 'et0',
        'soil_moisture_0_to_100cm_mean': 'soil_moisture',
        'soil_temperature_0_to_100cm_mean': 'soil_temp'
    }

    df = df.rename(columns = rename_map)
    logger.debug(f"{len(rename_map)} columns renamed.")
    return df

def add_day_of_year(df: pd.DataFrame) -> pd.DataFrame:
    """Add a ``day_of_year`` column derived from ``time``.
 
    Args:
        df: DataFrame with a datetime ``time`` column.
 
    Returns:
        A new DataFrame with an integer ``day_of_year`` column (1-366).
    """
    df = df.copy()
    df['day_of_year'] = df['time'].dt.dayofyear
    logger.debug("Added 'day_of_year' column")
    return df

def add_metadata(df: pd.DataFrame, location: dict) -> pd.DataFrame:
    """Add location and extraction-timestamp metadata columns.
 
    Args:
        df: DataFrame to enrich.
        location: Location record with ``name``, ``country``, ``latitude``
            and ``longitude`` keys.
 
    Returns:
        A new DataFrame with ``city``, ``country``, ``latitude``,
        ``longitude`` and ``extracted_at`` (UTC) columns added.
    """
    df = df.copy()
    df['city'] = location['name']
    df['country'] = location['country']
    df['latitude'] = location['latitude']
    df['longitude'] = location['longitude']
    df['extracted_at'] = pd.Timestamp.now(tz="UTC")
    logger.debug("Added metadata columns")
    return df

def transform_weather_data(df: pd.DataFrame, location: dict) -> pd.DataFrame:
    """Run the full transformation pipeline on raw weather data.
 
    Applies, in order: datetime parsing, column renaming, day-of-year
    derivation and metadata enrichment.
 
    Args:
        df: Raw weather DataFrame as returned by the extraction step.
        location: Location record used to populate metadata columns.
 
    Returns:
        The fully transformed DataFrame, ready to be loaded.
    """
    logger.info("Starting data transformation.")
    
    df = time_to_datetime(df)
    df = rename_columns(df)
    df = add_day_of_year(df)
    df = add_metadata(df, location)
    
    logger.success("Data transformation completed.")
    return df

