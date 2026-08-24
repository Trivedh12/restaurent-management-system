import file_utils
GST_PERCENT = 5
SERVICE_CHARGE_PERCENT = 5
PACKING_CHARGE = 10.0

DISCOUNT_THRESHOLD = 2000   
DISCOUNT_PERCENT = 10


def calculate_bill(order, *extra_charges, **kwargs):
    """
    demonstrating *args and **kwargs here.
    extra_charges - any number of extra flat charges (packing charge, delivery etc)
    kwargs        - optional overrides like service_charge_percent

    Calculation order (matters!):
        subtotal -> discount -> after_discount -> service charge -> extra
        charges -> GST (on the taxable amount) -> grand total
    """
    subtotal = order.total

    discount = subtotal * (DISCOUNT_PERCENT / 100) if subtotal > DISCOUNT_THRESHOLD else 0.0
    after_discount = subtotal - discount

    service_charge_percent = kwargs.get("service_charge_percent", SERVICE_CHARGE_PERCENT)
    service_charge = after_discount * (service_charge_percent / 100)

    extra_total = sum(extra_charges)  

    taxable_amount = after_discount + service_charge + extra_total
    gst = taxable_amount * (GST_PERCENT / 100)
    grand_total = taxable_amount + gst

    return {
        "subtotal": round(subtotal, 2),
        "discount": round(discount, 2),
        "after_discount": round(after_discount, 2),
        "service_charge": round(service_charge, 2),
        "extra_charges": round(extra_total, 2),
        "gst": round(gst, 2),
        "grand_total": round(grand_total, 2),
    }


def build_receipt_lines(order, breakdown, payment_result):
    width = 62
    lines = []
    add = lines.append

    add("=" * width)
    add("SPICE ROUTE RESTAURANT".center(width))
    add("RESTAURANT & FAMILY DINING".center(width))
    add("=" * width)
    add(f"Order ID : #{order.order_id}")
    add(f"Date     : {file_utils.current_date_str()}")
    add(f"Time     : {file_utils.current_time_str()}")
    add("-" * width)
    add(f"{'ITEM':<30}{'QTY':>6}{'AMOUNT':>18}")
    add("-" * width)

    for oi in order.items:
        amount_str = "Rs." + format(oi.subtotal, ",.2f")
        if oi.variant_label:
            add(oi.menu_item.name)
            detail = f"  {oi.variant_label}"
            add(f"{detail:<30}{oi.quantity:>6}{amount_str:>18}")
        else:
            add(f"{oi.menu_item.name:<30}{oi.quantity:>6}{amount_str:>18}")

    add("-" * width)
    add(f"{'Subtotal':<44}{('Rs.' + format(breakdown['subtotal'], ',.2f')):>18}")
    if breakdown["discount"] > 0:
        add(f"{'Discount (' + str(DISCOUNT_PERCENT) + '%)':<44}{('-Rs.' + format(breakdown['discount'], ',.2f')):>18}")
        add(f"{'After Discount':<44}{('Rs.' + format(breakdown['after_discount'], ',.2f')):>18}")
    add(f"{'Service Charge (' + str(SERVICE_CHARGE_PERCENT) + '%)':<44}{('Rs.' + format(breakdown['service_charge'], ',.2f')):>18}")
    add(f"{'Extra Charge':<44}{('Rs.' + format(breakdown['extra_charges'], ',.2f')):>18}")
    add(f"{'GST (' + str(GST_PERCENT) + '%)':<44}{('Rs.' + format(breakdown['gst'], ',.2f')):>18}")
    add("-" * width)
    add(f"{'GRAND TOTAL':<44}{('Rs.' + format(breakdown['grand_total'], ',.2f')):>18}")
    add("=" * width)

    add(f"\nPayment Method: {payment_result['method']}")
    add(f"Payment Status: {payment_result['status']}")
    if payment_result.get("transaction_id"):
        add(f"Transaction ID: {payment_result['transaction_id']}")
    if payment_result.get("method") == "CASH" and payment_result.get("status") == "PAID":
        add(f"Amount Paid   : Rs.{payment_result['amount_paid']:.2f}")
        add(f"Change        : Rs.{payment_result['change']:.2f}")
    elif payment_result.get("method") == "CARD" and payment_result.get("status") == "PAID":
        add(f"Card          : **** {payment_result['card_last4']}")
    elif payment_result.get("method") == "UPI" and payment_result.get("status") == "PAID":
        add(f"UPI ID        : {payment_result['upi_id']}")

    add("\n" + "=" * width)
    add("Thank you for dining with us!".center(width))
    add("Please visit again.".center(width))
    add("=" * width)

    return lines


def print_receipt(order, breakdown, payment_result):
    for line in build_receipt_lines(order, breakdown, payment_result):
        print(line)
