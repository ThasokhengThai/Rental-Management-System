from models.rental import Rental


# RentalSystem is the "manager". It keeps three plain lists:
#   self.vehicles  -> [Car, Motorcycle, ...]
#   self.customers -> [Customer, ...]
#   self.rentals   -> [Rental, ...]
# To find something, we loop through the list and compare IDs.

class RentalSystem:
    def __init__(self):
        self.vehicles = []
        self.customers = []
        self.rentals = []

    # ---------- Finding things (loop through a list) ----------
    def find_vehicle(self, num):
        for v in self.vehicles:
            if v.num == num:
                return v
        return None                         # not found

    def find_customer(self, customer_id):
        for c in self.customers:
            if c.customer_id == customer_id:
                return c
        return None

    def find_rental(self, rental_id):
        for r in self.rentals:
            if r.rental_id == rental_id:
                return r
        return None

    # ---------- Vehicles ----------
    def add_vehicle(self, vehicle):
        if self.find_vehicle(vehicle.num) is not None:
            raise ValueError("Vehicle number already exists")
        self.vehicles.append(vehicle)

    def get_all_vehicles(self):
        return self.vehicles

    def get_available_vehicles(self):
        result = []
        for v in self.vehicles:
            if v.is_available:
                result.append(v)
        return result

    def search_vehicles(self, keyword=""):
        key = keyword.strip().lower()
        result = []
        for v in self.vehicles:
            if key in v.num.lower() or key in v.brand.lower() or key in v.model.lower():
                result.append(v)
        return result

    # ---------- Customers ----------
    def add_customer(self, customer):
        if self.find_customer(customer.customer_id) is not None:
            raise ValueError("Customer ID already exists")
        self.customers.append(customer)

    def get_all_customers(self):
        return self.customers

    # ---------- Rent & Return ----------
    def rent_vehicle(self, rental_id, customer_id, vehicle_num, days, payment_status="Paid"):
        if self.find_rental(rental_id) is not None:
            raise ValueError("Rental ID already exists")

        customer = self.find_customer(customer_id)
        vehicle = self.find_vehicle(vehicle_num)

        if customer is None:
            raise ValueError("Customer not found")
        if vehicle is None:
            raise ValueError("Vehicle not found")
        if not vehicle.is_available:
            raise ValueError("Vehicle is already rented")
        if vehicle.needs_license() and not customer.has_license():
            raise ValueError("Driver's license is required to rent a car")

        rental = Rental(rental_id, customer, vehicle, days, payment_status)
        vehicle.is_available = False
        self.rentals.append(rental)
        return rental

    def return_vehicle(self, rental_id, late_days=0):
        rental = self.find_rental(rental_id)
        if rental is None:
            raise ValueError("Rental ID not found")
        if rental.status == "Returned":
            raise ValueError("Vehicle already returned")
        return rental.return_vehicle(late_days)

    def get_all_rentals(self):
        return self.rentals

    def get_active_rentals(self):
        result = []
        for r in self.rentals:
            if r.status == "Active":
                result.append(r)
        return result

    # ---------- Dashboard ----------
    def get_dashboard_stats(self):
        revenue = 0.0
        for r in self.rentals:
            if r.payment_status == "Paid":
                revenue = revenue + r.total_cost

        return {
            "total_vehicles": len(self.vehicles),
            "available_vehicles": len(self.get_available_vehicles()),
            "active_rentals": len(self.get_active_rentals()),
            "total_customers": len(self.customers),
            "total_revenue": revenue,
        }

