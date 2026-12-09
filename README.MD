# Landing Forecast

A Python-based demand forecasting application that generates monthly SKU-level demand forecasts using **Amazon Chronos-2** and stores the results in a Microsoft SQL Server database.

The application retrieves historical demand and budget data from SQL Server, prepares time series for forecasting, generates probabilistic forecasts, and writes the results to a dedicated database table.

## Project Structure

```text
.
├── notebooks/
│   └── Landing.ipynb
├── .env.example
├── pyproject.toml
└── src/
    └── landing_forecast/
        ├── config.py
        ├── data/
        │   ├── connections.py
        │   ├── data.py
        │   ├── __init__.py
        │   └── query.py
        ├── __init__.py
        ├── main.py
        └── predict.py
```

### Main Components

| File | Description |
|---|---|
| `main.py` | Command-line entry point for running forecasts. |
| `predict.py` | Loads the Chronos-2 model and generates demand forecasts. |
| `config.py` | Manages application configuration and environment variables. |
| `data/connections.py` | Creates SQLAlchemy connections to SQL Server. |
| `data/data.py` | Retrieves input data, prepares time series, and writes forecast results. |
| `data/query.py` | Contains SQL queries used to retrieve the required data. |
| `notebooks/Landing.ipynb` | Jupyter notebook for exploration and development. |
| `.env.example` | Example environment configuration file. |
| `pyproject.toml` | Project metadata and dependency configuration. |

## How It Works

The forecasting process consists of the following steps:

1. **Retrieve revision parameters**

   The application retrieves revision-specific parameters from SQL Server using the provided revision ID (`revid`).

2. **Load input data**

   Historical actual demand, budget demand, and date dimension data are retrieved from the database.

3. **Prepare time series**

   - Actual and budget data are combined, unless budget-only mode is enabled.
   - SKUs with zero maximum budget quantity are excluded.
   - Monthly identifiers (`shmonth`) are mapped to dates.
   - Data is prepared in the format expected by Chronos-2.

4. **Generate forecasts**

   The Amazon Chronos-2 model generates probabilistic demand forecasts for each SKU.

   The following quantiles are requested:

   - 10th percentile (`0.1`)
   - 50th percentile (`0.5`)
   - 90th percentile (`0.9`)

   Negative forecast values are replaced with zero.

5. **Combine historical and forecast data**

   Forecast results are appended to the input data. Forecast records are assigned `flag = 2`.

6. **Write results to SQL Server**

   The complete dataset is inserted into the `NewLanding` table in the configured destination database.

## Requirements

- Python 3.10 or later (subject to compatibility with the dependencies in `pyproject.toml`).
- Microsoft SQL Server access.
- Microsoft ODBC Driver 18 for SQL Server.
- NVIDIA GPU with CUDA support for the configured model execution.
- Python dependencies specified in `pyproject.toml`.

The application uses:

- [Amazon Chronos-2](https://huggingface.co/amazon/chronos-2) for time series forecasting.
- [PyTorch](https://pytorch.org/) as the model execution framework.
- [Pandas](https://pandas.pydata.org/) for data manipulation.
- [SQLAlchemy](https://www.sqlalchemy.org/) and `pyodbc` for database connectivity.
- [Pydantic Settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) for configuration management.

## Installation

Clone the repository:

```bash
git clone <repository-url>
cd <repository-directory>
```

Install the project and its dependencies:

```bash
pip install -e .
```

For GPU execution, install a PyTorch version compatible with your CUDA environment.

## Configuration

The application uses environment variables to configure database connections through Pydantic Settings.

### Environment Variables

The following variables are required:

| Variable | Description | Default |
|---|---|---|
| `SERVER` | SQL Server hostname or address. | Required |
| `DB` | Database used to retrieve input data. | Required |
| `DB_INSERT` | Database used to store forecast results. | Required |
| `USERNAME` | SQL Server username. | Required |
| `PASSWORD` | SQL Server password. | Required |
| `DRIVER` | SQL Server ODBC driver. | `ODBC Driver 18 for SQL Server` |

### Environment Example

An example configuration file (`.env.example`) is provided in the project root:

```env
SERVER=your-server
DB=your-source-database
DB_INSERT=your-destination-database
USERNAME=your-username
PASSWORD=your-password
DRIVER=ODBC Driver 18 for SQL Server
```

To configure the application:

1. Copy `.env.example` to `.env`:

   ```bash
   cp .env.example .env
   ```

2. Update the values in `.env` with your database connection details.

3. Keep `.env` out of version control to avoid exposing sensitive credentials.

The `.env.example` file serves as a template and should contain placeholder values only.

## Usage

The application can be executed through its command-line interface.

### Basic Execution

Generate a 24-month forecast for a specific revision:

```bash
python -m landing_forecast.main --revid 123 --start 140710 --end 140909
```

### Custom Forecast Horizon

Specify the number of months to forecast:

```bash
python -m landing_forecast.main --revid 123 --forecasts 12 --start 140710 --end 140909
```

### Budget-Only Forecasting

Use budget data as the only input instead of combining actual and budget data:

```bash
python -m landing_forecast.main --revid 123 --budget --start 140710 --end 140909
```

### Available Arguments

| Argument | Required | Default | Description |
|---|---|---|---|
| `--revid` | Yes | - | Revision ID used to retrieve the input data and parameters. |
| `--start` | Yes | - | Start month for the landing. |
| `--end` | Yes | - | Last month for the landing. |
| `--forecasts` | No | `24` | Number of months to forecast. |
| `--budget` | No | `False` | Uses budget data only when enabled. |

## Forecasting Model

The application uses the pretrained `amazon/chronos-2` model.

The model is loaded through `Chronos2Pipeline.from_pretrained()` and cached using `lru_cache`, avoiding repeated model initialization within the same Python process.

Model configuration:

```python
Chronos2Pipeline.from_pretrained(
    "amazon/chronos-2",
    device_map="cuda" if torch.accelerator.is_available() else "cpu"
)
```

Forecast generation uses the following parameters:

| Parameter | Value |
|---|---|
| Model | `amazon/chronos-2` |
| Device | CUDA or CPU|
| Prediction length | Configurable, default 24 months |
| Quantile levels | 0.1, 0.5, 0.9 |
| ID column | `rayvarzid` |
| Timestamp column | `date` |
| Target column | `qty` |

The output of `predict_df()` contains probabilistic forecast information. The application currently uses the `predictions` column as the forecast quantity.

## Database Output

Forecast results are inserted into the `NewLanding` table in the destination database.

The output includes the original input records and the newly generated forecast records.

Forecast records contain the following information:

| Column | Description |
|---|---|
| `rayvarzid` | SKU identifier. |
| `shmonth` | Forecast month identifier. |
| `qty` | Forecast demand quantity. |
| `flag` | Record type. Forecast records use `2`. |
| `revisionname` | Revision name retrieved from the database. |
| `InsertDate` | Date on which the records are inserted. |
| `islast` | Indicator initialized to `0`. |

The `date` column is used internally during forecasting and is removed before database insertion.

**Note:** The application uses `if_exists='append'` when writing to `NewLanding`. Existing records are not automatically replaced or deleted.

## Running from Python

The forecasting function can also be imported and used directly:

```python
from landing_forecast.predict import predict

final_df, forecast_df = predict(
    revid=123,
    forecast_months=24,
    only_budget=False
)
```

The function returns two DataFrames:

- `final_df`: Historical/input data combined with forecast results.
- `forecast_df`: Forecast records only.

To write the results to SQL Server:

```python
from landing_forecast.data.data import write_data

write_data(
    df=final_df,
    revid=123
)
```