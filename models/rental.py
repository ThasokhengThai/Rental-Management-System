class Rental:
    def __init__(self, rental_id, customer, vehicle, days, payment_status="Paid"):
        if days <= 0:
            raise ValueError("Days must be greater than 0")
        self.rental_id = rental_id
        self.customer = customer           # a Customer object
        self.vehicle = vehicle             # a Car or Motorcycle object
        self.days = days
        self.late_days = 0
        self.penalty_fee = 0.0
        # Polymorphism: works for Car AND Motorcycle, each uses its own cal_rent
        self.total_cost = vehicle.cal_rent(days)
        self.payment_status = payment_status
        self.status = "Active"

    def return_vehicle(self, late_days=0):
        if late_days < 0:
            raise ValueError("Late days cannot be negative")
        self.late_days = late_days
        # Penalty = 1.5 x daily rent for every late day
        self.penalty_fee = late_days * self.vehicle.get_rent() * 1.5
        self.total_cost = self.total_cost + self.penalty_fee
        self.status = "Returned"
        self.vehicle.is_available = True
        return self.total_cost

    def to_dict(self):
        return {
            "rental_id": self.rental_id,
            "customer_id": self.customer.customer_id,
            "customer_name": self.customer.name,
            "vehicle_num": self.vehicle.num,
            "vehicle_name": self.vehicle.brand + " " + self.vehicle.model,
            "days": self.days,
            "late_days": self.late_days,
            "penalty_fee": self.penalty_fee,
            "total_cost": self.total_cost,
            "payment_status": self.payment_status,
            "status": self.status,
        }

