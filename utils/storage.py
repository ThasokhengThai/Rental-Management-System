import json
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

VEHICLES_FILE = DATA_DIR / "vehicles.json"
CUSTOMERS_FILE = DATA_DIR / "customers.json"
RENTALS_FILE = DATA_DIR / "rentals.csv"

RENTAL_COLUMNS = [
    "rental_id",
    "customer_id",
    "vehicle_id",
    "start_date",
    "end_date",
    "return_date",
    "total_cost",
    "penalty",
    "status",
    "payment_status",
]


def load_json(path: Path | str) -> list[dict]:
    file_path = Path(path)
    if not file_path.exists():
        return []
    try:
        with file_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
                
        if isinstance(data, list):
            return data
        else:
            return []
    except json.JSONDecodeError:
        return []


def save_json(path: Path | str, data: list[dict]) -> None:
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with file_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def load_rentals_df(path: Path | str = RENTALS_FILE) -> pd.DataFrame:
    file_path = Path(path)
    if not file_path.exists() or file_path.stat().st_size == 0:
        return pd.DataFrame(columns=RENTAL_COLUMNS)
    return pd.read_csv(file_path)


def save_rentals_df(df: pd.DataFrame, path: Path | str = RENTALS_FILE) -> None:
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(file_path, index=False)


def append_rental(record: dict, path: Path | str = RENTALS_FILE) -> pd.DataFrame:
    df = load_rentals_df(path)
    rental_id = record.get("rental_id")

    if not rental_id:
        raise ValueError("Rental ID is required.")

    if rental_id in df["rental_id"].astype(str).values:
        raise ValueError("Rental ID already exists.")

    new_row = pd.DataFrame([record])
    df = pd.concat([df, new_row], ignore_index=True)
    save_rentals_df(df, path)
    return df