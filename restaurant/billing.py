from restaurant.exceptions import (InvalidOrder, InvalidTaxRate,
                                   InvalidTipPercent)
from restaurant.order import Order


class Bill:
    """The bill for an order, with tax and an optional tip."""

    def __init__(self, order, tip_percent=0.0):
        self.set_order(order)
        self.set_tax_rate(0.10)
        self.set_tip_percent(tip_percent)

    def get_order(self):
        return self._order

    def set_order(self, new_order):
        if not isinstance(new_order, Order):
            raise InvalidOrder(new_order)
        self._order = new_order

    def get_tax_rate(self):
        return self._tax_rate

    def set_tax_rate(self, new_tax_rate):
        if (not isinstance(new_tax_rate, (int, float))
                or not 0 <= new_tax_rate <= 1):
            raise InvalidTaxRate(new_tax_rate)
        self._tax_rate = float(new_tax_rate)

    def get_tip_percent(self):
        return self._tip_percent

    def set_tip_percent(self, new_tip_percent):
        if (not isinstance(new_tip_percent, (int, float))
                or not 0 <= new_tip_percent <= 100):
            raise InvalidTipPercent(new_tip_percent)
        self._tip_percent = float(new_tip_percent)

    def subtotal(self):
        return self._order.subtotal()

    def tax(self):
        return round(self.subtotal() * self._tax_rate, 2)

    def tip(self):
        return round(self.subtotal() * self._tip_percent / 100, 2)

    def total(self):
        """Returns the amount to pay: subtotal plus tax plus tip."""
        return round(self.subtotal() + self.tax() + self.tip(), 2)

    def receipt(self):
        """Returns the receipt as text ready to print."""
        width = 42
        order = self._order
        rows = [
            f"Table {order.get_table_number()}  |  "
            f"Order {order.get_order_id()}",
            "-" * width,
        ]
        for item, qty in order.get_lines().values():
            rows.append(f"{qty} x {item.get_name():<26}"
                        f"${item.get_price() * qty:>8.2f}")
        rows.append("-" * width)
        rows.append(f"{'Subtotal':<30}${self.subtotal():>11.2f}")
        rows.append(f"{'Tax (' + str(round(self._tax_rate * 100)) + '%)':<30}"
                    f"${self.tax():>11.2f}")
        rows.append(f"{'Tip':<30}${self.tip():>11.2f}")
        rows.append(f"{'TOTAL':<30}${self.total():>11.2f}")
        return "\n".join(rows)
