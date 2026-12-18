import csv

from restaurant.exceptions import (InvalidCategory, InvalidItemId,
                                   InvalidMenuItems, InvalidName,
                                   InvalidPrice, ItemNotFoundError)

CATEGORIES = ["Starter", "Main", "Dessert", "Drink"]


class MenuItem:
    """A dish or drink on the menu."""

    def __init__(self, item_id, name, category, price):
        self.set_item_id(item_id)
        self.set_name(name)
        self.set_category(category)
        self.set_price(price)

    def __str__(self):
        return (f"{self._item_id:<5}{self._name:<22}"
                f"{self._category:<10}{self.formatted_price()}")

    def get_item_id(self):
        return self._item_id

    def set_item_id(self, new_item_id):
        item_id = str(new_item_id).strip().upper()
        if (len(item_id) != 3 or not item_id[0].isalpha()
                or not item_id[1:].isdigit()):
            raise InvalidItemId(new_item_id)
        self._item_id = item_id

    def get_name(self):
        return self._name

    def set_name(self, new_name):
        name = str(new_name).strip()
        if not 2 <= len(name) <= 30 or not name.replace(" ", "").isalpha():
            raise InvalidName(new_name)
        self._name = name

    def get_category(self):
        return self._category

    def set_category(self, new_category):
        category = str(new_category).strip().title()
        if category not in CATEGORIES:
            raise InvalidCategory(new_category)
        self._category = category

    def get_price(self):
        return self._price

    def set_price(self, new_price):
        if not isinstance(new_price, (int, float)) or new_price < 0:
            raise InvalidPrice(new_price)
        self._price = float(new_price)

    def formatted_price(self):
        return f"${self._price:.2f}"

    def matches_category(self, category):
        return self._category.lower() == category.lower()

    def discounted_price(self, percent):
        """Returns the price after taking off a percentage."""
        return round(self._price * (1 - percent / 100), 2)


class Menu:
    """All the menu items, stored by their ID."""

    def __init__(self):
        self.set_items({})

    def get_items(self):
        return self._items

    def set_items(self, new_items):
        if not isinstance(new_items, dict) or not all(
                isinstance(item, MenuItem) for item in new_items.values()):
            raise InvalidMenuItems(new_items)
        self._items = dict(new_items)

    def add_item(self, item):
        self._items[item.get_item_id()] = item

    def find_item(self, item_id):
        if item_id not in self._items:
            raise ItemNotFoundError(item_id)
        return self._items[item_id]

    def all_items(self):
        return list(self._items.values())

    def items_by_category(self, category):
        return [item for item in self._items.values()
                if item.matches_category(category)]

    def load_from_csv(self, path):
        """Reads menu items from a CSV file."""
        with open(path, newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                self.add_item(MenuItem(row["id"], row["name"],
                                       row["category"], float(row["price"])))
