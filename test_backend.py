from models.vehicle import Car, Motorcycle
from models.customer import Customer
from services.rental_system import RentalSystem
from utils.storage import Storage

system = RentalSystem()

# Load the saved data from the data/ folder
storage = Storage()
storage.load_all(system)

# Starter sample data (only the very first time, when nothing is saved yet)
if not system.get_all_vehicles() and not system.get_all_customers():
    system.add_vehicle(Car("C01", "Toyota", "Camry", 45, 5))
    system.add_vehicle(Motorcycle("M01", "Honda", "Click", 10, 125))
    system.add_customer(Customer("CU01", "Sokha", "012345678", "ID-112233", "DL-1001"))
    system.add_customer(Customer("CU02", "Dara", "098765432", "ID-445566"))
    system.add_customer(Customer("CU03", "Lucas Martin", "077889900", "P-987654"))

running = True
while running:
    print("\n=== VEHICLE RENTAL MANAGEMENT SYSTEM ===")
    print("1. Add Vehicle")
    print("2. Add Customer")
    print("3. Search / Check Vehicles")
    print("4. View Customers")
    print("5. Rent Vehicle")
    print("6. Return Vehicle")
    print("7. Check Rentals & Dashboard Stats")
    print("0. Exit")

    choice = input("Enter choice: ").strip()

    try:
        if choice == "1":
            v_type = input("Type (car / moto): ").strip().lower()
            num = input("Vehicle ID/Plate: ").strip()
            brand = input("Brand: ").strip()
            model = input("Model: ").strip()
            rent = float(input("Daily Rent ($): "))
            if v_type == "car":
                seats = int(input("Seat capacity: "))
                system.add_vehicle(Car(num, brand, model, rent, seats))
            else:
                cc = int(input("Engine CC: "))
                system.add_vehicle(Motorcycle(num, brand, model, rent, cc))
            print("Vehicle added successfully!")

        elif choice == "2":
            cid = input("Customer ID: ").strip()
            name = input("Full Name: ").strip()
            phone = input("Phone: ").strip()
            id_card = input("National ID / Passport: ").strip()
            license_no = input("Driver License (leave blank if none): ").strip()
            system.add_customer(Customer(cid, name, phone, id_card, license_no))
            print("Customer added successfully!")

        elif choice == "3":
            keyword = input("Search keyword (or press Enter to see all): ")
            for v in system.search_vehicles(keyword):
                print(v.to_dict())

        elif choice == "4":
            for c in system.get_all_customers():
                print(c.to_dict())

        elif choice == "5":
            rid = input("Rental ID: ").strip()
            cid = input("Customer ID: ").strip()
            vnum = input("Vehicle ID/Plate: ").strip()
            days = int(input("Number of days: "))
            rental = system.rent_vehicle(rid, cid, vnum, days)
            print(f"Rented! Total Cost: ${rental.total_cost:.2f}")

        elif choice == "6":
            rid = input("Rental ID to return: ").strip()
            late_days = int(input("Late days (0 if on time): "))
            final_cost = system.return_vehicle(rid, late_days)
            print(f"Returned! Final Cost: ${final_cost:.2f}")

        elif choice == "7":
            print("\n--- All Rentals ---")
            for r in system.get_all_rentals():
                print(r.to_dict())
            print("\n--- Dashboard Stats ---")
            print(system.get_dashboard_stats())

        elif choice == "0":
            print("Goodbye!")
            running = False

        else:
            print("Invalid choice. Please enter 0 to 7.")

        # Save everything to the data/ folder after every action
        storage.save_all(system)

    except ValueError as e:
        print("Error:", e)
