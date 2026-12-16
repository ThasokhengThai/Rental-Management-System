import csv
import os
from models.vehicle import Car, Motorcycle
from models.customer import Customer
from models.rental import Rental

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

class Storage:
    def __init__(self, folder=None):
        if folder is None:
            folder = DATA_DIR
        self.folder = folder
        os.makedirs(folder, exist_ok=True)

        self.vehicles_file = os.path.join(folder, "vehicles.csv")
        self.customers_file = os.path.join(folder, "customers.csv")
        self.rentals_file = os.path.join(folder, "rentals.csv")

    def save_all(self, system):
        temp = self.vehicles_file + ".tmp"
        with open(temp, "w", newline="", encoding="utf-8") as f:
            fields = ["num", "type", "brand", "model", "rent", "is_available", "extra"]
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for v in system.get_all_vehicles():
                writer.writerow(v.to_dict())
        os.replace(temp, self.vehicles_file)

        temp = self.customers_file + ".tmp"
        with open(temp, "w", newline="", encoding="utf-8") as f:
            fields = ["customer_id", "name", "phone", "id_card", "license_no"]
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for c in system.get_all_customers():
                writer.writerow(c.to_dict())
        os.replace(temp, self.customers_file)

        temp = self.rentals_file + ".tmp"
        with open(temp, "w", newline="", encoding="utf-8") as f:
            fields = ["rental_id", "customer_id", "customer_name", "vehicle_num",
                      "vehicle_name", "days", "late_days", "penalty_fee",
                      "total_cost", "payment_status", "status"]
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for r in system.get_all_rentals():
                writer.writerow(r.to_dict())
        os.replace(temp, self.rentals_file)

    def load_all(self, system):
        system.vehicles = []
        system.customers = []
        system.rentals = []

        if os.path.exists(self.vehicles_file):
            with open(self.vehicles_file, "r", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    available = (row["is_available"] == "True")
                    if row["type"] == "Car":
                        v = Car(row["num"], row["brand"], row["model"],
                                float(row["rent"]), int(row["extra"]), available)
                    else:
                        v = Motorcycle(row["num"], row["brand"], row["model"],
                                       float(row["rent"]), int(row["extra"]), available)
                    system.add_vehicle(v)

        if os.path.exists(self.customers_file):
            with open(self.customers_file, "r", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    c = Customer(row["customer_id"], row["name"], row["phone"],
                                 row["id_card"], row["license_no"])
                    system.add_customer(c)

        if os.path.exists(self.rentals_file):
            with open(self.rentals_file, "r", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    customer = system.find_customer(row["customer_id"])
                    vehicle = system.find_vehicle(row["vehicle_num"])
                    # skip a rental whose customer or vehicle is missing from the files
                    if customer is None or vehicle is None:
                        continue
                    r = Rental(row["rental_id"], customer, vehicle,
                               int(row["days"]), row["payment_status"])
                    r.late_days = int(row["late_days"])
                    r.penalty_fee = float(row["penalty_fee"])
                    r.total_cost = float(row["total_cost"])
                    r.status = row["status"]
                    system.rentals.append(r)