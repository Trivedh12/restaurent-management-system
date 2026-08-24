from menu_manager import Menu
from models import Order, CashPayment, CardPayment, UPIPayment
from billing import calculate_bill, print_receipt, PACKING_CHARGE, SERVICE_CHARGE_PERCENT
import item_options
from exceptions import ItemNotFoundError, InvalidQuantityError, EmptyOrderError, InvalidOptionError
import file_utils

WIDTH = 62

id_gen = file_utils.order_id_generator(file_utils.get_next_order_id())



def read_int(prompt, allow_cancel=False):
    while True:
        raw = input(prompt).strip()
        if allow_cancel and raw == "":
            return None
        try:
            return int(raw)
        except ValueError:
            print("[error] Invalid input. Please enter a valid number.")


def read_positive_int(prompt):
    while True:
        value = read_int(prompt)
        if value is None:
            continue
        try:
            if value <= 0:
                raise InvalidQuantityError("quantity has to be at least 1")
            return value
        except InvalidQuantityError as e:
            print(f"[error] {e}")


def print_header(title):
    print("\n" + "=" * WIDTH)
    print(title.center(WIDTH))
    print("=" * WIDTH)


# ---------------------------------------------------------------------------
# menu setup
# ---------------------------------------------------------------------------

def setup_menu():
    """load menu from json, or seed it with default items if the file is empty"""
    menu = Menu()
    records = file_utils.load_menu_records()

    if not records:
        print("[info] no menu found, loading default items...")
        records = file_utils.default_menu_seed()
        file_utils.save_menu_records(records)

    menu.load_from_records(records)
    return menu


# ---------------------------------------------------------------------------
# ordering flow
# ---------------------------------------------------------------------------

def choose_option(option_group):
    """shows an OptionGroup's choices and returns the picked Choice, or None if
    the customer backs out"""
    print(f"\n{option_group.prompt}\n")
    for i, choice in enumerate(option_group.choices, start=1):
        print(f"{i}. {choice.label:<15}Rs.{choice.price:.2f}")
    print("0. Cancel")

    while True:
        raw = input("\nEnter your choice: ").strip()
        try:
            pick = int(raw)
        except ValueError:
            print("[error] Invalid input. Please enter a valid number.")
            continue

        if pick == 0:
            return None
        try:
            if not (1 <= pick <= len(option_group.choices)):
                raise InvalidOptionError("that's not one of the listed options")
            return option_group.choices[pick - 1]
        except InvalidOptionError as e:
            print(f"[error] {e}")


def add_item_flow(menu, order):
    
    print("\nEnter item ID to add (or 0 to go back)")
    item_id = read_int("Item ID: ", allow_cancel=False)

    if item_id == 0:
        return

    try:
        item = menu.get_item(item_id)
        if item is None:
            raise ItemNotFoundError(f"no item with id {item_id}")
    except ItemNotFoundError as e:
        print(f"[error] {e}")
        return

    print(f"\nYou selected: {item.name}")

    option_group = item_options.build_option_group(item)

    if option_group is not None:
        option_choice = choose_option(option_group)
        if option_choice is None:
            print("Cancelled.")
            return
        qty = 1  
    else:
        option_choice = None
        qty = read_positive_int(f"Quantity of {item.name}: ")

    line = order.add_item(item, qty, option_choice)

    print("\n" + Y_TICK + " Added to your order\n")
    print(item.name)
    if option_choice:
        print(f"  {option_group.unit_label} : {option_choice.label}")
    print(f"  Quantity : {line.quantity}")
    print(f"  Amount   : Rs.{line.subtotal:.2f}")


Y_TICK = "\u2713"  


def display_cart(order):
    print("\n" + "-" * WIDTH)
    print("CURRENT ORDER".center(WIDTH))
    print("-" * WIDTH)

    if order.is_empty():
        print("(no items yet)")
    else:
        for i, oi in enumerate(order.items, start=1):
            label = oi.menu_item.name
            if oi.variant_label:
                label += f" - {oi.variant_label}"
            print(f"{i}. {label}")
            print(f"   Qty: {oi.quantity:<10}{('Rs.' + format(oi.subtotal, ',.2f')):>20}")

    print("-" * WIDTH)
    print(f"{'Current Subtotal:':<40}{('Rs.' + format(order.total, ',.2f')):>20}")
    print("-" * WIDTH)


def remove_item_flow(order):
    if order.is_empty():
        print("[info] your order is empty, nothing to remove.")
        return

    display_cart(order)
    position = read_int("\nEnter line number to remove (0 to cancel): ", allow_cancel=False)
    if position == 0:
        return
    if order.remove_item_at(position):
        print("Item removed.")
    else:
        print("[error] no such line number.")


def order_loop(menu, order):
    while True:
        display_cart(order)
        print("\n1. Add More Items")
        print("2. Remove Item")
        print("3. View Order")
        print("4. Checkout")
        print("5. Cancel Order")
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_item_flow(menu, order)
        elif choice == "2":
            remove_item_flow(order)
        elif choice == "3":
            display_cart(order)
        elif choice == "4":
            if checkout(order):
                return
        elif choice == "5":
            print("Order cancelled.")
            return
        else:
            print("[error] invalid option, pick between 1-5")


def start_new_order(menu):
    order = Order(next(id_gen))
    print_header("STARTING NEW ORDER")
    print(f"\nOrder ID: #{order.order_id}")
    print("\nPlease select items from our menu.")
    print("You can review your order before checkout.")
    print("-" * WIDTH)
    add_item_flow(menu, order)
    order_loop(menu, order)


# ---------------------------------------------------------------------------
# checkout + payment
# ---------------------------------------------------------------------------

def choose_payment_method():
    print("\n1. Cash")
    print("2. Card")
    print("3. UPI")
    choice = input("Payment method: ").strip()

    if choice == "2":
        return CardPayment()
    elif choice == "3":
        return UPIPayment()
    else:
        return CashPayment()


def checkout(order):
    try:
        if order.is_empty():
            raise EmptyOrderError("can't checkout an empty order, add something first")
    except EmptyOrderError as e:
        print(f"[error] {e}")
        return False

    breakdown = calculate_bill(order, PACKING_CHARGE, service_charge_percent=SERVICE_CHARGE_PERCENT)

    print_header("ORDER SUMMARY")
    display_cart(order)
    print(f"\n{'Subtotal':<30}Rs.{breakdown['subtotal']:>10.2f}")
    if breakdown["discount"] > 0:
        print(f"{'Discount (10%)':<30}-Rs.{breakdown['discount']:>9.2f}")
        print(f"{'After Discount':<30}Rs.{breakdown['after_discount']:>10.2f}")
    print(f"{'Service Charge':<30}Rs.{breakdown['service_charge']:>10.2f}")
    print(f"{'Extra Charge':<30}Rs.{breakdown['extra_charges']:>10.2f}")
    print(f"{'GST':<30}Rs.{breakdown['gst']:>10.2f}")
    print(f"{'GRAND TOTAL':<30}Rs.{breakdown['grand_total']:>10.2f}")

    payment_method = choose_payment_method()
    result = payment_method.pay(breakdown["grand_total"])

    if result["status"] == "CANCELLED":
        print("\n[info] Payment cancelled. Returning to your order.")
        return False

    print_receipt(order, breakdown, result)

    order_record = {
        "order_id": order.order_id,
        "items": [oi.to_dict() for oi in order.items],
        "subtotal": breakdown["subtotal"],
        "discount": breakdown["discount"],
        "after_discount": breakdown["after_discount"],
        "service_charge": breakdown["service_charge"],
        "extra_charges": breakdown["extra_charges"],
        "gst": breakdown["gst"],
        "grand_total": breakdown["grand_total"],
        "payment_method": result["method"],
        "payment_status": result["status"],
        "timestamp": file_utils.timestamp_now(),
    }
    file_utils.append_order_log(order_record)
    order.status = "COMPLETED"
    return True


# ---------------------------------------------------------------------------
# menu browsing / search / categories
# ---------------------------------------------------------------------------

def search_menu(menu):
    keyword = input("Search: ").strip()
    results = menu.search_by_name(keyword)

    if not results:
        print("No matching items found.")
        return

    print_header("SEARCH RESULTS")
    menu.display_search_results(results)


def show_categories(menu):
    cats = menu.ordered_categories()
    print("\nAvailable categories:")
    for c in cats:
        count = len(menu.items_by_category(c))
        print(f"  - {c} ({count} items)")


# ---------------------------------------------------------------------------
# admin
# ---------------------------------------------------------------------------

def admin_configure_options(option_type):
    if option_type == "biryani":
        print("Enter prices for: Single, Full, Handi, Jumbo")
        return [
            read_price("  Single price: "), read_price("  Full price: "),
            read_price("  Handi price: "), read_price("  Jumbo price: "),
        ]
    elif option_type == "bread":
        return [read_price("  Price per piece: ")]
    elif option_type == "pizza":
        print("Enter prices for: Small, Medium, Large")
        return [
            read_price("  Small price: "), read_price("  Medium price: "),
            read_price("  Large price: "),
        ]
    elif option_type == "drink":
        print("Enter prices for: 250 ml, 500 ml, 1 L")
        return [
            read_price("  250 ml price: "), read_price("  500 ml price: "),
            read_price("  1 L price: "),
        ]
    elif option_type == "rice":
        print("Enter prices for: Half, Full")
        return [read_price("  Half price: "), read_price("  Full price: ")]
    elif option_type == "scoop":
        return [read_price("  Price per scoop: ")]
    return []


def read_price(prompt):
    while True:
        raw = input(prompt).strip()
        try:
            price = float(raw)
            if price < 0:
                raise ValueError
            return price
        except ValueError:
            print("[error] enter a valid non-negative price")


def add_new_menu_item(menu):
    name = input("Item name: ").strip()
    category = input("Category (e.g. Starters/Main Course/Biryani/Breads): ").strip()
    base_price = read_price("Base price: ")

    option_type = None
    option_args = []

    has_options = input("Does this item have special options? (Y/N): ").strip().lower()
    if has_options == "y":
        available = item_options.available_option_types()
        print("\nAvailable option types:")
        for i, t in enumerate(available, start=1):
            print(f"  {i}. {t}")
        pick = read_int("Choose option type (0 for none): ", allow_cancel=False)
        if pick and 1 <= pick <= len(available):
            option_type = available[pick - 1]
            option_args = admin_configure_options(option_type)

    new_id = menu.next_available_id()
    menu.add_item(new_id, name, base_price, category, option_type, option_args)
    file_utils.save_menu_records(menu.to_records())
    print(f"\nAdded '{name}' with ID {new_id}")


# ---------------------------------------------------------------------------
# main menu / app loop
# ---------------------------------------------------------------------------

def print_main_menu():
    print("\n" + "=" * WIDTH)
    print("SPICE ROUTE RESTAURANT".center(WIDTH))
    print("=" * WIDTH)
    print("1. View Menu")
    print("2. Start New Order")
    print("3. Search Menu")
    print("4. View Categories")
    print("5. Admin - Add Menu Item")
    print("6. Exit")


def run():
    menu = setup_menu()

    while True:
        print_main_menu()
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            menu.display()
        elif choice == "2":
            start_new_order(menu)
        elif choice == "3":
            search_menu(menu)
        elif choice == "4":
            show_categories(menu)
        elif choice == "5":
            add_new_menu_item(menu)
        elif choice == "6":
            print("\nClosing down for the day. Thank you for visiting Spice Route!")
            break
        else:
            print("[error] invalid option, pick between 1-6")


if __name__ == "__main__":
    run()
