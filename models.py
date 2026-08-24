from abc import ABC, abstractmethod
from datetime import datetime

import file_utils
from exceptions import InvalidPaymentInputError


class MenuItem:
    

    def __init__(self, item_id, name, price, category, option_type=None, option_args=None):
        self.item_id = item_id
        self.name = name
        self._price = float(price)   
        self.category = category
        self.option_type = option_type
        self.option_args = option_args if option_args is not None else []

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, new_price):
        if new_price < 0:
            raise ValueError("price can't be negative, nice try")
        self._price = new_price

    @property
    def has_options(self):
        return self.option_type is not None

    def to_dict(self):
        return {
            "item_id": self.item_id,
            "name": self.name,
            "price": self._price,
            "category": self.category,
            "option_type": self.option_type,
            "option_args": self.option_args,
        }

    def __str__(self):
        tag = " *" if self.has_options else ""
        return f"{self.item_id:<5} {self.name:<28}Rs.{self._price:>8.2f}{tag}"


class OrderItem:
    

    def __init__(self, menu_item, quantity, option_choice=None):
        self.menu_item = menu_item
        self.quantity = quantity
        self.option_choice = option_choice

    @property
    def unit_price(self):
        return self.option_choice.price if self.option_choice else self.menu_item.price

    @property
    def subtotal(self):
        return self.unit_price * self.quantity

    @property
    def variant_label(self):
        
        return self.option_choice.label if self.option_choice else None

    def matches_variant(self, menu_item_id, variant_label):
        return self.menu_item.item_id == menu_item_id and self.variant_label == variant_label

    def to_dict(self):
        return {
            "name": self.menu_item.name,
            "variant": self.variant_label,
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "subtotal": round(self.subtotal, 2),
        }


class Order:

    def __init__(self, order_id):
        self.order_id = order_id
        self.items = []          # list of OrderItem
        self.timestamp = datetime.now()   # date and time module usage
        self.status = "OPEN"

    def add_item(self, menu_item, quantity, option_choice=None):
        
        for oi in self.items:
            if oi.matches_variant(menu_item.item_id, option_choice.label if option_choice else None):
                oi.quantity += quantity
                return oi
        new_line = OrderItem(menu_item, quantity, option_choice)
        self.items.append(new_line)
        return new_line

    def remove_item_at(self, position):
        index = position - 1
        if 0 <= index < len(self.items):
            del self.items[index]
            return True
        return False

    @property
    def total(self):
        return sum(oi.subtotal for oi in self.items)

    def is_empty(self):
        return len(self.items) == 0


# ---------- payment stuff (abstraction + polymorphism) ----------

class PaymentMethod(ABC):
    

    method_name = "UNKNOWN"

    def __init__(self):
        self.status = "PENDING"
        self.transaction_id = None

    @abstractmethod
    def pay(self, amount):
        
        pass


class CashPayment(PaymentMethod):
    method_name = "CASH"

    def pay(self, amount):
        print(f"\nAmount Payable: Rs.{amount:.2f}")
        while True:
            raw = input("Cash received (or type 'cancel'): Rs.").strip()
            if raw.lower() == "cancel":
                self.status = "CANCELLED"
                return {"status": "CANCELLED", "method": self.method_name, "transaction_id": None}

            try:
                received = float(raw)
                if received <= 0:
                    raise InvalidPaymentInputError("amount must be a positive number")
            except ValueError:
                print("[warning] Invalid input. Please enter a valid number.")
                continue
            except InvalidPaymentInputError as e:
                print(f"[warning] {e}")
                continue

            if received < amount:
                short = amount - received
                print(f"\nInsufficient cash.")
                print(f"Amount required : Rs.{amount:.2f}")
                print(f"Amount received : Rs.{received:.2f}")
                print(f"Short by        : Rs.{short:.2f}")
                print("Please enter the correct amount.\n")
                continue

            change = round(received - amount, 2)
            self.status = "PAID"
            self.transaction_id = file_utils.generate_transaction_id("CASH")
            return {
                "status": self.status,
                "method": self.method_name,
                "transaction_id": self.transaction_id,
                "amount_paid": received,
                "change": change,
            }


class CardPayment(PaymentMethod):
    method_name = "CARD"

    def pay(self, amount):
        print(f"\nAmount Payable: Rs.{amount:.2f}")
        while True:
            raw = input("Enter last 4 digits of card (or type 'cancel'): ").strip()
            if raw.lower() == "cancel":
                self.status = "CANCELLED"
                return {"status": "CANCELLED", "method": self.method_name, "transaction_id": None}

            if not file_utils.is_valid_card_last4(raw):
                print("[warning] Please enter exactly 4 digits.")
                continue

            print("\nProcessing card payment...")
            self.status = "PAID"
            self.transaction_id = file_utils.generate_transaction_id("CARD")
            return {
                "status": self.status,
                "method": self.method_name,
                "transaction_id": self.transaction_id,
                "card_last4": raw,
            }


class UPIPayment(PaymentMethod):
    method_name = "UPI"

    def pay(self, amount):
        print(f"\nAmount Payable: Rs.{amount:.2f}")
        while True:
            raw = input("Enter UPI ID (or type 'cancel'): ").strip()
            if raw.lower() == "cancel":
                self.status = "CANCELLED"
                return {"status": "CANCELLED", "method": self.method_name, "transaction_id": None}

            if not file_utils.is_valid_upi_id(raw):
                print("[warning] That doesn't look like a valid UPI ID (e.g. name@bank).")
                continue

            print("\nProcessing UPI payment...")
            self.status = "PAID"
            self.transaction_id = file_utils.generate_transaction_id("UPI")
            return {
                "status": self.status,
                "method": self.method_name,
                "transaction_id": self.transaction_id,
                "upi_id": raw,
            }
