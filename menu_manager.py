
from models import MenuItem

CATEGORY_ORDER = [
    "Starters", "Main Course", "Biryani", "Breads",
    "Pizza", "Rice", "Desserts", "Beverages",
]


class Menu:
    def __init__(self):
        self.items = {}   

    def add_item(self, item_id, name, price, category, option_type=None, option_args=None):
        self.items[item_id] = MenuItem(item_id, name, price, category, option_type, option_args)

    def load_from_records(self, records):
        for r in records:
            self.add_item(
                r["item_id"], r["name"], r["price"], r["category"],
                r.get("option_type"), r.get("option_args", []),
            )

    def get_item(self, item_id):
        return self.items.get(item_id)

    def all_categories(self):
        
        return {item.category for item in self.items.values()}

    def items_by_category(self, category):
      
        return [item for item in self.items.values() if item.category.lower() == category.lower()]

    def search_by_name(self, keyword):
        keyword = keyword.lower()
        return [item for item in self.items.values() if keyword in item.name.lower()]

    def ordered_categories(self):
        present = self.all_categories()
        ordered = [c for c in CATEGORY_ORDER if c in present]
        extras = sorted(present - set(ordered))
        return ordered + extras

    def display(self):
        width = 62
        print("=" * width)
        print("SPICE ROUTE RESTAURANT".center(width))
        print("OUR MENU".center(width))
        print("=" * width)

        for category in self.ordered_categories():
            items = sorted(self.items_by_category(category), key=lambda x: x.name)
            if not items:
                continue
            heading = f" {category.upper()} "
            print(f"\n{heading:-^{width}}")
            print(f"{'ID':<6}{'ITEM':<38}{'PRICE':>16}")
            print("-" * width)
            for item in items:
                price_str = f"Rs.{item.price:>10.2f}"
                marker = "  *" if item.has_options else ""
                print(f"{item.item_id:<6}{item.name:<38}{price_str:>16}{marker}")

        print("\n" + "=" * width)
        print("* has customizable options (portion / size / pieces / scoops)".center(width))
        print("=" * width)

    def display_search_results(self, results):
        width = 52
        print("-" * width)
        print(f"{'ID':<6}{'ITEM':<28}{'CATEGORY':<18}")
        print("-" * width)
        for item in results:
            print(f"{item.item_id:<6}{item.name:<28}{item.category:<18}")
        print("-" * width)

    def to_records(self):
        return [item.to_dict() for item in self.items.values()]

    def next_available_id(self):
        if not self.items:
            return 1
        return max(self.items.keys()) + 1
