# Air Quality Exposure Data Platform

A local data lakehouse built with **Python, PySpark, Apache Spark, Parquet, and GitHub Actions** to process and analyse EPA PM2.5 air quality measurements for 2024.

The project implements a layered data engineering architecture—Bronze, Silver, and Gold—to transform raw air quality observations into analytical datasets suitable for reporting and further analysis.

## Project Overview

Fine particulate matter (PM2.5) is an important indicator of air pollution. This project processes EPA hourly PM2.5 measurements to understand pollution patterns across monitoring stations and geographic regions.

The pipeline focuses on:

- Ingesting large-scale raw environmental data.
- Applying schema enforcement and data type standardisation.
- Preserving source observations while validating data quality.
- Generating daily, annual station-level, and state-level analytical datasets.
- Automating code and notebook validation through GitHub Actions.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and ingestion |
| PySpark | Distributed data transformations |
| Apache Spark | Data processing engine |
| Parquet | Columnar data storage |
| Pandas | Initial exploration and fixed-width data parsing |
| Jupyter Notebook / DataSpell | Development environment |
| Git & GitHub | Version control and collaboration |
| GitHub Actions | Continuous integration and automated validation |

## Architecture

```text
                  EPA Raw Dataset
                         |
                         v
                  BRONZE LAYER
              Source-faithful Parquet
                         |
                         v
                  SILVER LAYER
              Schema enforcement
              Data type conversion
              Data validation
                         |
                         v
                   GOLD LAYER
                         |
              +----------+----------+
              |          |          |
              v          v          v
           Daily      Annual      State
           PM2.5      Station     PM2.5
           Summary    Summary     Summary


                 GITHUB ACTIONS
                        |
                 Code Validation
                 Notebook Validation
```

## Data Pipeline

### 1. Bronze Layer

The raw EPA PM2.5 dataset is ingested and stored in Parquet format.

Key implementation decisions:

- Preserved the original source fields.
- Read raw CSV fields as strings to avoid unintended type inference.
- Preserved identifiers, including leading zeros.
- Avoided applying analytical transformations at the ingestion stage.

**Output:**

`data/bronze/epa/pm25_hourly_2024/`

### 2. Silver Layer

The Bronze dataset is transformed into a structured, typed dataset using PySpark.

Operations performed:

- Applied an explicit schema to the source columns.
- Converted dates, numerical measurements, coordinates and identifiers to appropriate data types.
- Trimmed whitespace before casting.
- Validated type conversions.
- Checked geographical coordinate ranges.
- Examined missing values and unusual measurements.
- Preserved negative and unusually high measurements instead of deleting them without sufficient justification.

**Output:**

`data/silver/epa/pm25_hourly_2024/`

### 3. Gold Layer

The Gold layer contains three analytical datasets.

#### A. Daily PM2.5 Summary

Aggregates observations by monitoring station, POC and local date.

Metrics:

- Average PM2.5
- Minimum PM2.5
- Maximum PM2.5
- Number of observations

**Output:** `data/gold/epa/daily_pm25/`

**Records:** 343,529

#### B. Annual Station-Level PM2.5 Summary

Aggregates daily results to produce annual station-level statistics.

Metrics:

- Annual average of daily PM2.5 averages
- Annual minimum and maximum PM2.5
- Number of days with observations
- Total observations

**Output:** `data/gold/epa/station_annual_pm25/`

**Records:** 1,025

*Note: The annual average is calculated from daily averages, giving each observed day equal weight. It is not an hourly-observation-weighted annual average.*

#### C. State-Level PM2.5 Summary

Aggregates observations geographically to calculate state-level PM2.5 statistics.

Metrics:

- Observation-weighted average PM2.5
- Minimum and maximum PM2.5
- Total observations
- Number of monitoring sites

**Output:** `data/gold/epa/state_pm25/`

**Records:** 53 geographic categories, including Country Of Mexico.

*Note: Geographic summaries are descriptive. Differences in station coverage and observation availability mean they should not be interpreted as definitive population exposure rankings.*

## Continuous Integration — GitHub Actions

GitHub Actions is used to automate lightweight project validation whenever code is pushed or a pull request is opened.

The CI workflow performs:

- Python environment setup.
- Installation of notebook validation dependencies.
- Python syntax compilation for Python files in the notebooks directory.
- Jupyter notebook parsing and schema validation using `nbformat`.

The workflow does not execute notebook cells or run the full Spark pipeline. This keeps CI lightweight and avoids downloading or processing millions of records on every push.

## Dataset Information

| Attribute | Value |
|---|---|
| Data source | US Environmental Protection Agency (EPA) |
| Parameter | PM2.5 |
| Parameter code | 88101 |
| Reporting year | 2024 |
| Raw records processed | 8,139,551 |
| Unique monitoring sites | 925 |
| Measurement unit | µg/m³ |

## Data Quality and Validation

Validation was performed across the Silver and Gold layers.

Checks included:

- Data type conversion validation.
- Null value analysis.
- Coordinate range validation.
- Duplicate key checks for Gold datasets.
- Daily minimum, maximum and average consistency.
- Observation count validation.
- Annual aggregation consistency.
- Gold dataset read-back verification.

The pipeline preserves unusual measurements, including negative values and extreme observations, rather than silently discarding potentially meaningful source data.

One daily statistical consistency anomaly was identified and left unchanged for further investigation. Therefore, the project does not claim that every validation check passed.

## Project Structure

```text
air-quality-lakehouse/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── data/
│   ├── raw/
│   │   └── epa/
│   │       └── hourly_88101_2024.csv
│   │
│   ├── bronze/
│   │   └── epa/
│   │       └── pm25_hourly_2024/
│   │
│   ├── silver/
│   │   └── epa/
│   │       └── pm25_hourly_2024/
│   │
│   └── gold/
│       └── epa/
│           ├── daily_pm25/
│           ├── station_annual_pm25/
│           └── state_pm25/
│
├── notebooks/
│   ├── 01_bronze.ipynb
│   ├── 02_silver.ipynb
│   └── 03_gold.ipynb
│
├── .gitignore
└── README.md
```

*Note: Data directories are excluded from version control and must be populated locally.*

## Running the Project

### Prerequisites

- Python 3.11
- Java 17
- PySpark 3.5.x
- Pandas
- Jupyter Notebook or DataSpell

### Installation

Create and activate a Python virtual environment:

```bash
python -m venv env
```

Windows PowerShell:

```powershell
.\env\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install pyspark pandas jupyter
```

Ensure Java is installed and available through `JAVA_HOME`.

### Dataset Setup

Place the EPA hourly PM2.5 CSV dataset in:

```text
data/raw/epa/hourly_88101_2024.csv
```

The raw dataset is not included in the Git repository because of its size.

### Execution Order

Run the notebooks in the following order:

1. `01_bronze.ipynb` — ingest raw EPA data and create Bronze Parquet.
2. `02_silver.ipynb` — apply schema, transformations and validation.
3. `03_gold.ipynb` — generate analytical datasets and perform Gold-level checks.

## Engineering Decisions

- **Explicit schema over automatic inference:** Prevents incorrect conversion of identifiers and time fields.
- **Parquet storage:** Provides a columnar format suitable for analytical workloads.
- **Layered architecture:** Separates ingestion, standardisation and analytical transformations.
- **Preservation of unusual observations:** Avoids introducing unsupported assumptions into environmental data.
- **Observation counts:** Retains information about daily data completeness instead of assuming every station reports a full 24 observations.
- **Weighted geographic aggregation:** Uses observation counts when calculating state-level averages.
- **Automated validation:** GitHub Actions provides a repeatable way to validate code changes.

## Future Work

- **NOAA weather data integration:** Connect EPA monitoring sites with NOAA station metadata using geographic proximity and station identifiers where applicable.
- **Weather enrichment:** Incorporate relevant NOAA weather observations to investigate relationships between weather conditions and PM2.5 measurements.
- **Cloud deployment:** Explore deploying the lakehouse pipeline on a cloud data platform.
- **Pipeline orchestration:** Introduce workflow orchestration for scheduled and repeatable ingestion and transformation.

## Limitations

- The project currently processes EPA PM2.5 data for 2024 only.
- It is a local Spark implementation, not a deployed cloud platform.
- Actual NOAA weather observations are not integrated.
- The Gold datasets are analytical summaries, not population-weighted exposure estimates.
- The project does not currently implement scheduled production ingestion.
- GitHub Actions validates code syntax and notebook structure but does not execute the Spark pipeline.

## Outcome

The project processes **over 8.1 million EPA observations** through a Bronze–Silver–Gold lakehouse pipeline and produces three analytical datasets at daily, station-year and geographic levels.

It demonstrates practical data engineering concepts including large-scale data ingestion, schema management, distributed transformations, columnar storage, analytical aggregation, data quality validation and continuous integration.