class Customer:
    def __init__(self, customer_id, name, phone, id_card, license_no=""):
        if name == "" or phone == "" or id_card == "":
            raise ValueError("Name, phone, and ID card/passport are required")
        self.customer_id = customer_id
        self.name = name
        self.__phone = phone               # private
        self.__id_card = id_card           # private
        self.__license_no = license_no     # private

    def get_phone(self):
        return self.__phone

    def get_id_card(self):
        return self.__id_card

    def get_license_no(self):
        return self.__license_no

    def has_license(self):
        return self.__license_no != ""

    def to_dict(self):
        return {
            "customer_id": self.customer_id,
            "name": self.name,
            "phone": self.__phone,
            "id_card": self.__id_card,
            "license_no": self.__license_no,
        }
 
