# Climate Data Ingestion

A Python ETL pipeline that extracts historical daily climate data from the Open-Meteo(https://open-meteo.com/) API, transforms it into a clean tabular format, and stores it as Parquet.

The flow resolves a city name into coordinates (geocoding), fetches the configured daily weather variables, and produces an analysis-ready dataset.

## Architecture

The project follows the **Extract → Transform → Load** pattern, with each stage isolated in its own module:

```
config.yaml > config.py > extract.py > transform.py > load.py > climate_data.parquet
                                    (main.py orchestrates the three stages)
```

- **Extract** (`src/extract.py`): geocodes the city and fetches the daily variables from the API.
- **Transform** (`src/transform.py`): parses dates, renames columns, adds derived and metadata columns.
- **Load** (`src/load.py`): writes the result to Parquet via PyArrow.
- **Config** (`src/config.py`): centralized loading of parameters from `config.yaml`.

## Project structure

```
climate-data-ingestion/
├── config/
│   └── config.yaml          # Parameters: city, dates, variables, paths
├── data/
│   └── processed/           # Parquet output
├── notebooks/               # Exploration and validation
├── src/
│   ├── config.py
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── main.py              # Pipeline entry point
├── requirements.txt
└── README.md
```

## How to run

1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Adjust the parameters in `config/config.yaml` (city, date range, variables).

4. Run the pipeline from the project root:
   ```bash
   python -m src.main
   ```

The result is saved to `data/processed/climate_data.parquet`.

## Configuration

All parameters live in `config/config.yaml`:

- `geocoding.city`: target city.
- `weather_api.start_date` / `end_date`: historical date range.
- `weather_api.daily_variables`: list of daily variables to extract.
- `paths`: output directories and file name.

> When a city search returns more than one result, the pipeline prompts for an interactive choice in the terminal.

## Tech stack

- **Python**
- **pandas** — data manipulation
- **requests** — API access
- **PyArrow** — Parquet writing
- **loguru** — structured logging
- **PyYAML** — configuration parsing
