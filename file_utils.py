

import json
import os
import re
import uuid
from datetime import datetime

DATA_DIR = "data"
MENU_FILE = os.path.join(DATA_DIR, "menu.json")
ORDERS_FILE = os.path.join(DATA_DIR, "orders_log.json")


def ensure_data_dir():
    
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        print(f"[info] created '{DATA_DIR}' folder since it didn't exist")


def load_menu_records():
    ensure_data_dir()
    if not os.path.exists(MENU_FILE):
        return []
    try:
        with open(MENU_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError) as e:
        print(f"[error] couldn't read menu file, starting empty. Reason: {e}")
        return []


def save_menu_records(records):
    ensure_data_dir()
    with open(MENU_FILE, "w") as f:
        json.dump(records, f, indent=4)


def load_order_logs():
    ensure_data_dir()
    if not os.path.exists(ORDERS_FILE):
        return []
    try:
        with open(ORDERS_FILE, "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []   


def append_order_log(order_dict):
    ensure_data_dir()
    logs = load_order_logs()
    logs.append(order_dict)
    with open(ORDERS_FILE, "w") as f:
        json.dump(logs, f, indent=4)


def get_next_order_id(default_start=1001):
    logs = load_order_logs()
    if not logs:
        return default_start
    highest = max((entry.get("order_id", 0) for entry in logs), default=0)
    return max(highest + 1, default_start)


def order_id_generator(start=1001):
    current = start
    while True:
        yield current
        current += 1


def is_valid_card_last4(digits):
    return bool(re.match(r"^\d{4}$", digits.strip()))


def is_valid_upi_id(upi_id):
    pattern = r"^[\w.\-]{2,256}@[A-Za-z]{2,64}$"
    return bool(re.match(pattern, upi_id.strip()))


def generate_transaction_id(prefix="TXN"):
    return f"{prefix}-{uuid.uuid4().hex[:8].upper()}"


def timestamp_now():
    return datetime.now().strftime("%d-%m-%Y %I:%M %p")


def current_date_str():
    return datetime.now().strftime("%d-%m-%Y")


def current_time_str():
    return datetime.now().strftime("%I:%M %p")


def default_menu_seed():
    return [
        # ---- Starters ----
        {"item_id": 1, "name": "Chicken 65", "price": 210.0, "category": "Starters",
         "option_type": None, "option_args": []},
        {"item_id": 2, "name": "Gobi Manchurian", "price": 150.0, "category": "Starters",
         "option_type": None, "option_args": []},
        {"item_id": 3, "name": "Masala Papad", "price": 40.0, "category": "Starters",
         "option_type": None, "option_args": []},

        # ---- Main Course ----
        {"item_id": 4, "name": "Paneer Butter Masala", "price": 220.0, "category": "Main Course",
         "option_type": None, "option_args": []},
        {"item_id": 5, "name": "Dal Tadka", "price": 160.0, "category": "Main Course",
         "option_type": None, "option_args": []},

        # ---- Biryani (portion based, price differs per item) ----
        {"item_id": 6, "name": "Veg Biryani", "price": 160.0, "category": "Biryani",
         "option_type": "biryani", "option_args": [160, 260, 380, 650]},
        {"item_id": 7, "name": "Chicken Biryani", "price": 180.0, "category": "Biryani",
         "option_type": "biryani", "option_args": [180, 300, 450, 800]},
        {"item_id": 8, "name": "Mutton Biryani", "price": 260.0, "category": "Biryani",
         "option_type": "biryani", "option_args": [260, 420, 620, 1100]},

        # ---- Breads (sold in 2/4/6 piece bundles) ----
        {"item_id": 9, "name": "Butter Naan", "price": 35.0, "category": "Breads",
         "option_type": "bread", "option_args": [35]},
        {"item_id": 10, "name": "Plain Naan", "price": 25.0, "category": "Breads",
         "option_type": "bread", "option_args": [25]},
        {"item_id": 11, "name": "Garlic Naan", "price": 45.0, "category": "Breads",
         "option_type": "bread", "option_args": [45]},
        {"item_id": 12, "name": "Tandoori Roti", "price": 20.0, "category": "Breads",
         "option_type": "bread", "option_args": [20]},

        # ---- Pizza (size based) ----
        {"item_id": 13, "name": "Margherita Pizza", "price": 180.0, "category": "Pizza",
         "option_type": "pizza", "option_args": [180, 280, 380]},
        {"item_id": 14, "name": "Farmhouse Pizza", "price": 220.0, "category": "Pizza",
         "option_type": "pizza", "option_args": [220, 340, 460]},

        # ---- Rice (half/full portion) ----
        {"item_id": 15, "name": "Jeera Rice", "price": 90.0, "category": "Rice",
         "option_type": "rice", "option_args": [90, 160]},
        {"item_id": 16, "name": "Veg Fried Rice", "price": 120.0, "category": "Rice",
         "option_type": "rice", "option_args": [120, 200]},

        # ---- Desserts ----
        {"item_id": 17, "name": "Gulab Jamun", "price": 60.0, "category": "Desserts",
         "option_type": None, "option_args": []},
        {"item_id": 18, "name": "Vanilla Ice Cream", "price": 40.0, "category": "Desserts",
         "option_type": "scoop", "option_args": [40]},

        # ---- Beverages (volume based, plus a couple of simple ones) ----
        {"item_id": 19, "name": "Cold Coffee", "price": 90.0, "category": "Beverages",
         "option_type": None, "option_args": []},
        {"item_id": 20, "name": "Fresh Lime Soda", "price": 60.0, "category": "Beverages",
         "option_type": "drink", "option_args": [60, 100, 170]},
        {"item_id": 21, "name": "Masala Chai", "price": 30.0, "category": "Beverages",
         "option_type": None, "option_args": []},
    ]
