from restaurant.exceptions import (InvalidOrderId, InvalidOrderLines,
                                   InvalidQuantityError, InvalidTableNumber,
                                   ItemNotFoundError)
from restaurant.menu import MenuItem


class Order:
    """Order of table requested with each item and its quantity."""

    def __init__(self, order_id, table_number):
        self.set_order_id(order_id)
        self.set_table_number(table_number)
        self.set_lines({})

    def get_order_id(self):
        return self._order_id

    def set_order_id(self, new_order_id):
        order_id = str(new_order_id).strip().upper()
        if (len(order_id) < 2 or order_id[0] != "O" 
            or not order_id[1:].isdigit()):
            raise InvalidOrderId(new_order_id)
        self._order_id = order_id

    def get_table_number(self):
        return self._table_number

    def set_table_number(self, new_table_number):
        if (not isinstance(new_table_number, int) 
                or not 1 <= new_table_number <= 99):
            raise InvalidTableNumber(new_table_number)
        self._table_number = new_table_number

    def get_lines(self):
        return self._lines

    def set_lines(self, new_lines):
        if not isinstance(new_lines, dict) or not all(
                isinstance(pair, tuple) and len(pair) == 2
                and isinstance(pair[0], MenuItem)
                and isinstance(pair[1], int) and pair[1] > 0
                for pair in new_lines.values()):
            raise InvalidOrderLines(new_lines)
        self._lines = dict(new_lines)

    def add_item(self, item, quantity=1):
        """Adds item to the order with its quantity. 
        If it is already there, the quantity goes up."""
        if quantity <= 0:
            raise InvalidQuantityError(quantity)
        item_id = item.get_item_id()
        _, current = self._lines.get(item_id, (item, 0))
        self._lines[item_id] = (item, current + quantity)

    def remove_item(self, item_id, quantity=1):
        """Removes some or all of an item. 
        Deletes the line if none are left."""
        if item_id not in self._lines:
            raise ItemNotFoundError(item_id)
        item, current = self._lines[item_id]
        if quantity <= 0 or quantity > current:
            raise InvalidQuantityError(quantity)
        if quantity == current:
            del self._lines[item_id]
        else:
            self._lines[item_id] = (item, current - quantity)

    def subtotal(self):
        """Returns the price of the items, before tax and tip."""
        return sum(item.get_price() * qty 
                   for item, qty in self._lines.values())

    def is_empty(self):
        return not self._lines

    def describe(self):
        return [f"{qty} x {item.get_name()}"
                for item, qty in self._lines.values()]
