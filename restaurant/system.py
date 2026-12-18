import os
from datetime import datetime

from restaurant.billing import Bill
from restaurant.exceptions import (EmptyOrderError, InvalidMenu,
                                   InvalidOpenOrders, InvalidOrderCounter,
                                   InvalidSalesLogPath, OrderNotFoundError)
from restaurant.menu import Menu
from restaurant.order import Order


class RestaurantSystem:
    """Keeps track of the menu, open orders, bills and the sales log."""

    def __init__(self, menu_path, sales_log_path):
        self._menu = Menu()
        self._menu.load_from_csv(menu_path)
        self.set_sales_log_path(sales_log_path)
        self.set_open_orders({})
        self.set_order_counter(0)

    def get_menu(self):
        return self._menu

    def set_menu(self, new_menu):
        if not isinstance(new_menu, Menu):
            raise InvalidMenu(new_menu)
        self._menu = new_menu

    def get_sales_log_path(self):
        return self._sales_log_path

    def set_sales_log_path(self, new_path):
        if not isinstance(new_path, str) or not new_path.strip():
            raise InvalidSalesLogPath(new_path)
        self._sales_log_path = new_path

    def get_open_orders(self):
        return self._open_orders

    def set_open_orders(self, new_open_orders):
        if not isinstance(new_open_orders, dict) or not all(
                isinstance(order, Order) 
                for order in new_open_orders.values()):
            raise InvalidOpenOrders(new_open_orders)
        self._open_orders = dict(new_open_orders)

    def get_order_counter(self):
        return self._order_counter

    def set_order_counter(self, new_counter):
        if not isinstance(new_counter, int) or new_counter < 0:
            raise InvalidOrderCounter(new_counter)
        self._order_counter = new_counter

    def open_order(self, table_number):
        """Opens a new order for a table and gives it the next order ID."""
        order_id = f"O{self.get_order_counter() + 1:03d}"
        order = Order(order_id, table_number)
        self.set_order_counter(self.get_order_counter() + 1)
        self._open_orders[order_id] = order
        return order

    def find_order(self, order_id):
        if order_id not in self._open_orders:
            raise OrderNotFoundError(order_id)
        return self._open_orders[order_id]

    def list_open_orders(self):
        return list(self._open_orders.values())

    def add_items_to_order(self, order_id, selections):
        """Adds items to an order from (item ID, quantity) pairs. 
        If any ID is wrong, nothing is added."""
        order = self.find_order(order_id)
        items = [(self._menu.find_item(item_id), quantity)
                 for item_id, quantity in selections]
        for item, quantity in items:
            order.add_item(item, quantity)

    def remove_item_from_order(self, order_id, item_id, quantity):
        self.find_order(order_id).remove_item(item_id, quantity)

    def close_order(self, order_id, tip_percent=0.0):
        """Closes an order, logs the sale and returns the bill."""
        order = self.find_order(order_id)
        if order.is_empty():
            raise EmptyOrderError(order_id)
        bill = Bill(order, tip_percent)
        self._log_sale(bill)
        del self._open_orders[order_id]
        return bill

    def _log_sale(self, bill):
        """Writes one line about a closed sale to the log file."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        order = bill.get_order()
        line = (f"{timestamp} | {order.get_order_id()} | "
                f"table {order.get_table_number()} | "
                f"total {bill.total():.2f}\n")
        with open(self._sales_log_path, "a", encoding="utf-8") as log:
            log.write(line)

    def total_sales(self):
        """Returns the total of all sales in the log file."""
        if not os.path.exists(self._sales_log_path):
            return 0.0
        total = 0.0
        with open(self._sales_log_path, encoding="utf-8") as log:
            for line in log:
                total += float(line.rsplit("total ", 1)[1])
        return round(total, 2)
