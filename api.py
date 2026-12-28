from __future__ import annotations

import threading
from contextlib import asynccontextmanager
from pathlib import Path

import duckdb
from fastapi import FastAPI, HTTPException

BASE_DIR = Path(__file__).resolve().parent

TRANSFER_FILES = {
    "taxi": BASE_DIR / "taxi_transfer.csv",
    "airplane": BASE_DIR / "airplane_transfer.csv",
}

SCHEMA = {
    "taxi": {
        "table": "taxi_transfer",
        "table_comment": (
            "Short distance transfer statistics of taxi trips between cities "
            "and the elapsed time of the transfer."
        ),
        "columns": [
            {
                "name": "transfer_id",
                "data_type": "NUMBER",
                "primary_key": True,
                "comment": "sequential number serving as primary key for table",
            },
            {
                "name": "pickup_city",
                "data_type": "VARCHAR(100)",
                "primary_key": False,
                "comment": "start city of a taxi transfer",
            },
            {
                "name": "dropoff_city",
                "data_type": "VARCHAR(100)",
                "primary_key": False,
                "comment": "end or destination city of a taxi transfer",
            },
            {
                "name": "transfer_time",
                "data_type": "NUMBER",
                "primary_key": False,
                "comment": (
                    "The elapsed time in minutes of the taxi transfer from start "
                    "city to destination city."
                ),
            },
        ],
    },
    "airplane": {
        "table": "airplane_transfer",
        "table_comment": (
            "Long distance transfer statistics of airplane trips between cities "
            "and the elapsed time of the transfer."
        ),
        "columns": [
            {
                "name": "transfer_id",
                "data_type": "NUMBER",
                "primary_key": True,
                "comment": "sequential number serving as primary key for table",
            },
            {
                "name": "departure_city",
                "data_type": "VARCHAR(100)",
                "primary_key": False,
                "comment": "departure airport",
            },
            {
                "name": "arrival_city",
                "data_type": "VARCHAR(100)",
                "primary_key": False,
                "comment": "arrival city",
            },
            {
                "name": "transfer_time",
                "data_type": "NUMBER",
                "primary_key": False,
                "comment": (
                    "The elapsed time in hours of the airplane transfer from start "
                    "city to destination city."
                ),
            },
        ],
    },
}

connection = duckdb.connect(database=":memory:")
connection_lock = threading.Lock()


def initialize_duckdb() -> None:
    try:
        connection.execute("LOAD httpfs")
    except duckdb.Error:
        connection.execute("INSTALL httpfs")
        connection.execute("LOAD httpfs")


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_duckdb()
    yield


app = FastAPI(
    title="Transfer Data API",
    description="Taxi and airplane transfer data queried with DuckDB.",
    lifespan=lifespan,
)


def query_transfer_taxi() -> list[dict[str, object]]:
    csv_path = TRANSFER_FILES["taxi"]
    if not csv_path.is_file():
        raise HTTPException(status_code=404, detail=f"Data file not found: {csv_path.name}")

    sql = """
        SELECT transfer_id, pickup_city, dropoff_city, transfer_time
        FROM read_csv(
            ?,
            delim = ';',
            header = false,
            skip = 1,
            columns = {
                'transfer_id': 'INTEGER',
                'pickup_city': 'VARCHAR',
                'dropoff_city': 'VARCHAR',
                'transfer_time': 'DOUBLE'
            }
        )
        ORDER BY transfer_id
    """

    with connection_lock:
        result = connection.execute(sql, [str(csv_path)])
        columns = [description[0] for description in result.description]
        rows = result.fetchall()

    return [dict(zip(columns, row, strict=True)) for row in rows]


def query_transfer_airplan() -> list[dict[str, object]]:
    csv_path = TRANSFER_FILES["airplane"]
    if not csv_path.is_file():
        raise HTTPException(status_code=404, detail=f"Data file not found: {csv_path.name}")

    sql = """
        SELECT transfer_id, departure_city, arrival_city, transfer_time
        FROM read_csv(
            ?,
            delim = ';',
            header = false,
            skip = 1,
            columns = {
                'transfer_id': 'INTEGER',
                'departure_city': 'VARCHAR',
                'arrival_city': 'VARCHAR',
                'transfer_time': 'DOUBLE'
            }
        )
        ORDER BY transfer_id
    """

    with connection_lock:
        result = connection.execute(sql, [str(csv_path)])
        columns = [description[0] for description in result.description]
        rows = result.fetchall()

    return [dict(zip(columns, row, strict=True)) for row in rows]


@app.get("/taxi/transfer")
def taxi_transfer() -> list[dict[str, object]]:
    return query_transfer_taxi()


@app.get("/airplane/transfer")
def airplane_transfer() -> list[dict[str, object]]:
    return query_transfer_airplan()


@app.get("/ariplane/transfer", include_in_schema=False)
def misspelled_airplane_transfer() -> list[dict[str, object]]:
    """Compatibility alias for the spelling used in the test case."""
    return query_transfer_airplan()


@app.get("/taxi/schema")
def taxi_schema() -> dict[str, object]:
    return SCHEMA["taxi"]


@app.get("/airplane/schema")
def airplane_schema() -> dict[str, object]:
    return SCHEMA["airplane"]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
