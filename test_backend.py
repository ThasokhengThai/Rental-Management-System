from utils.storage import (
    CUSTOMERS_FILE,
    RENTALS_FILE,
    VEHICLES_FILE,
    append_rental,
    load_json,
    load_rentals_df,
    save_json,
)


def test_storage() -> None:
    vehicles = [
        {"vehicle_id": "V001", "type": "Car", "brand": "Toyota", "daily_rate": 45.0, "available": True},
        {"vehicle_id": "V002", "type": "Motorcycle", "brand": "Honda", "daily_rate": 15.0, "available": True},
    ]
    customers = [
        {"customer_id": "C001", "name": "Sokha", "phone": "012345678"},
    ]

    save_json(VEHICLES_FILE, vehicles)
    save_json(CUSTOMERS_FILE, customers)

    append_rental(
        {
            "rental_id": "R001",
            "customer_id": "C001",
            "vehicle_id": "V001",
            "start_date": "2026-12-05",
            "end_date": "2026-12-07",
            "total_cost": 90.0,
            "status": "active",
        },
        RENTALS_FILE,
    )

    print("Vehicles:", load_json(VEHICLES_FILE))
    print("Customers:", load_json(CUSTOMERS_FILE))
    print("Rentals:\n", load_rentals_df(RENTALS_FILE))


if __name__ == "__main__":
    test_storage()