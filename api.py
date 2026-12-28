from __future__ import annotations

import csv
from pathlib import Path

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

app = FastAPI(
    title="Transfer Data API",
    description="Taxi and airplane transfer data read from CSV files.",
)


def query_transfer(
    csv_path: Path, columns: tuple[str, str, str, str]
) -> list[dict[str, object]]:
    if not csv_path.is_file():
        raise HTTPException(status_code=404, detail=f"Data file not found: {csv_path.name}")

    with csv_path.open(newline="", encoding="utf-8") as csv_file:
        reader = csv.reader(csv_file, delimiter=";")
        next(reader, None)
        rows = [
            (int(row[0]), row[1], row[2], float(row[3]))
            for row in reader
        ]

    rows.sort(key=lambda row: row[0])
    return [dict(zip(columns, row, strict=True)) for row in rows]


def query_transfer_taxi() -> list[dict[str, object]]:
    return query_transfer(
        TRANSFER_FILES["taxi"],
        ("transfer_id", "pickup_city", "dropoff_city", "transfer_time"),
    )


def query_transfer_airplane() -> list[dict[str, object]]:
    return query_transfer(
        TRANSFER_FILES["airplane"],
        ("transfer_id", "departure_city", "arrival_city", "transfer_time"),
    )


@app.get("/taxi/transfer")
def taxi_transfer() -> list[dict[str, object]]:
    return query_transfer_taxi()


@app.get("/airplane/transfer")
def airplane_transfer() -> list[dict[str, object]]:
    return query_transfer_airplane()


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
