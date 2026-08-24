# Spice Route Restaurant - Console Ordering & Billing System (Python)

A professional, console-based restaurant ordering and billing system. No
customer/loyalty details are collected - it simulates a walk-in guest
browsing the menu, customizing and ordering food, reviewing the cart,
checking out, paying, and getting a proper receipt.

Pure Python only - no GUI frameworks, no web frameworks, no database.
Data is stored in JSON files under `data/`.

## How to run
```
python main.py
```
First run auto-creates a `data/` folder with a seeded `menu.json` (default
items across Starters, Main Course, Biryani, Breads, Pizza, Rice, Desserts
and Beverages). Every completed order is appended to `data/orders_log.json`,
and order numbers keep climbing across restarts (read from the log, not
reset to #1001 every run).

## Project structure
- `main.py` - the CLI menu loop and full ordering/checkout flow
- `models.py` - `MenuItem`, `OrderItem`, `Order`, and the `PaymentMethod`
  hierarchy (`CashPayment` / `CardPayment` / `UPIPayment`)
- `menu_manager.py` - `Menu` class: load/add/search/filter/display items,
  grouped-by-category professional menu formatting
- `item_options.py` - centralized item-customization system: biryani
  portions, naan/roti piece bundles, pizza/drink sizes, rice portions,
  ice-cream scoops. One place to change any price or add a new option type.
- `billing.py` - bill calculation (discount, service charge, GST) and the
  formatted receipt
- `file_utils.py` - JSON read/write, order id continuity, transaction id
  generation, card/UPI format validation
- `exceptions.py` - custom exceptions used across the project

## The flow
```
Welcome -> View Menu / Start New Order -> Select Item -> Item-specific
options (portion/size/pieces/scoops, if any) -> Quantity -> Added to Cart
-> Add More / Remove / View / Checkout -> Order Summary -> Discount (10%
over Rs.2000) -> Service Charge (5%) -> Packing Charge (Rs.10) -> GST (5%)
-> Grand Total -> Choose Payment (Cash/Card/UPI) -> Process Payment
-> Professional Receipt -> Saved to orders_log.json
```

## Item customization
Different item types ask different questions instead of a flat "quantity":
- **Biryani**: Single / Full / Handi / Jumbo portions (price differs per item)
- **Naan / Roti**: sold as 2 / 4 / 6 piece bundles
- **Pizza**: Small / Medium / Large
- **Drinks**: 250 ml / 500 ml / 1 L
- **Rice**: Half / Full
- **Ice cream**: 1 / 2 / 3 scoops
- Everything else: plain quantity, same as before

Ordering the exact same item with the exact same customization again
combines into one cart line instead of creating a duplicate.

## Billing rules
- Subtotal above Rs.2000 gets a flat 10% discount (no loyalty/membership
  involved - purely based on the order total)
- 5% service charge (on the post-discount amount)
- Rs.10 packing/extra charge
- 5% GST on the taxable amount
- Calculation order: Subtotal -> Discount -> Service Charge -> Extra Charge
  -> GST -> Grand Total

## Payments
- **Cash**: enter amount received; keeps asking again on insufficient cash
  (shows the shortfall) until enough is given, or type `cancel`
- **Card**: only the last 4 digits are collected (never full number/CVV/PIN)
- **UPI**: enter a UPI ID (format-checked); a simulated transaction ID is
  generated - no real payment gateway is contacted

## Admin
Option 5 on the main menu lets you add a new menu item, optionally attach
one of the existing option templates (biryani/bread/pizza/drink/rice/scoop)
with its own prices, and it's saved straight to `menu.json`.

## Topics demonstrated
Variables, strings, lists, tuples, dictionaries, sets, type conversion,
operators, conditionals, loops, functions (default args, `*args`,
`**kwargs`), lambdas, list/dict/set comprehensions, generators, modules,
JSON file handling, custom exceptions, classes, constructors, encapsulation
(`@property`), inheritance, abstraction (`ABC`), polymorphism, file
handling, regular expressions, and `datetime`.
