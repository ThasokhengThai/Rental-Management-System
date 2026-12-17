# Vehicle is the PARENT class. Car and Motorcycle are CHILD classes.

class Vehicle:
    def __init__(self, num, brand, model, rent, is_available=True):
        if rent <= 0:
            raise ValueError("Rent must be greater than 0")
        self.num = num
        self.brand = brand
        self.model = model
        self.__rent = float(rent)          # private (encapsulation)
        self.is_available = is_available

    def get_rent(self):
        return self.__rent

    def cal_rent(self, days):
        return self.__rent * days

    def needs_license(self):
        # Default: a vehicle does not need a license. Car will change this.
        return False


class Car(Vehicle):
    def __init__(self, num, brand, model, rent, seat_capacity=4, is_available=True):
        super().__init__(num, brand, model, rent, is_available)
        self.seat_capacity = seat_capacity

    # Overriding: same method name as the parent, different behavior
    def cal_rent(self, days):
        total = self.get_rent() * days
        if days >= 7:
            total = total * 0.9            # 10% discount for 7+ days
        return total

    def needs_license(self):
        return True

    def to_dict(self):
        return {
            "num": self.num,
            "type": "Car",
            "brand": self.brand,
            "model": self.model,
            "rent": self.get_rent(),
            "is_available": self.is_available,
            "extra": self.seat_capacity,
        }


class Motorcycle(Vehicle):
    def __init__(self, num, brand, model, rent, engine_cc=125, is_available=True):
        super().__init__(num, brand, model, rent, is_available)
        self.engine_cc = engine_cc

    # Overriding again, with a different rule
    def cal_rent(self, days):
        return self.get_rent() * days + 2  # $2 helmet fee

    def to_dict(self):
        return {
            "num": self.num,
            "type": "Motorcycle",
            "brand": self.brand,
            "model": self.model,
            "rent": self.get_rent(),
            "is_available": self.is_available,
            "extra": self.engine_cc,
        }
