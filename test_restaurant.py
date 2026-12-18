import os
import tempfile
import unittest

from restaurant.billing import Bill
from restaurant.exceptions import (EmptyOrderError, InvalidCategory,
                                   InvalidItemId, InvalidName, InvalidPrice,
                                   InvalidQuantityError, InvalidTableNumber,
                                   InvalidTaxRate, InvalidTipPercent,
                                   ItemNotFoundError, OrderNotFoundError)
from restaurant.menu import Menu, MenuItem
from restaurant.order import Order
from restaurant.system import RestaurantSystem

MENU_PATH = os.path.join("data", "menu.csv")


class MenuTests(unittest.TestCase):
    """Tests loading and searching the menu."""

    def setUp(self):
        self.menu = Menu()
        self.menu.load_from_csv(MENU_PATH)

    def test_menu_loads_all_items(self):
        self.assertEqual(len(self.menu.all_items()), 9)

    def test_find_item_returns_correct_item(self):
        self.assertEqual(self.menu.find_item("M01").get_name(),
                         "Margherita Pizza")

    def test_unknown_item_raises_error(self):
        with self.assertRaises(ItemNotFoundError):
            self.menu.find_item("Z99")

    def test_category_filter_ignores_case(self):
        self.assertEqual(len(self.menu.items_by_category("drink")), 3)

    def test_negative_price_raises_error(self):
        with self.assertRaises(InvalidPrice):
            MenuItem("X01", "Test", "Main", -1)

    def test_price_setter_updates_price(self):
        item = MenuItem("X01", "Test", "Main", 5)
        item.set_price(7.5)
        self.assertEqual(item.get_price(), 7.5)

    def test_invalid_item_id_raises_error(self):
        with self.assertRaises(InvalidItemId):
            MenuItem("ZZZ9", "Test", "Main", 5)

    def test_invalid_name_raises_error(self):
        with self.assertRaises(InvalidName):
            MenuItem("X01", "T3st", "Main", 5)

    def test_invalid_category_raises_error(self):
        with self.assertRaises(InvalidCategory):
            MenuItem("X01", "Test", "Snack", 5)


class OrderTests(unittest.TestCase):
    """Tests quantities, removing items and subtotals."""

    def setUp(self):
        self.pizza = MenuItem("M01", "Margherita Pizza", "Main", 9.50)
        self.order = Order("O001", 4)

    def test_same_item_quantities_are_combined(self):
        self.order.add_item(self.pizza, 2)
        self.order.add_item(self.pizza, 1)
        self.assertEqual(self.order.get_lines()["M01"][1], 3)

    def test_subtotal(self):
        self.order.add_item(self.pizza, 2)
        self.assertAlmostEqual(self.order.subtotal(), 19.00)

    def test_zero_quantity_raises_error(self):
        with self.assertRaises(InvalidQuantityError):
            self.order.add_item(self.pizza, 0)

    def test_removing_more_than_ordered_raises_error(self):
        self.order.add_item(self.pizza, 1)
        with self.assertRaises(InvalidQuantityError):
            self.order.remove_item("M01", 5)

    def test_removing_all_units_clears_the_line(self):
        self.order.add_item(self.pizza, 2)
        self.order.remove_item("M01", 2)
        self.assertTrue(self.order.is_empty())

    def test_removing_partial_quantity_keeps_the_line(self):
        self.order.add_item(self.pizza, 3)
        self.order.remove_item("M01", 1)
        self.assertEqual(self.order.get_lines()["M01"][1], 2)

    def test_removing_item_not_in_order_raises_error(self):
        with self.assertRaises(ItemNotFoundError):
            self.order.remove_item("M01", 1)

    def test_table_number_must_be_at_least_one(self):
        with self.assertRaises(InvalidTableNumber):
            self.order.set_table_number(0)


class BillTests(unittest.TestCase):
    """Tests the tax, tip and total calculations."""

    def setUp(self):
        self.order = Order("O001", 5)
        self.order.add_item(
            MenuItem("M02", "Caesar Salad", "Starter", 6.00), 2)
        self.order.add_item(
            MenuItem("M01", "Margherita Pizza", "Main", 9.50), 1)
        self.order.add_item(
            MenuItem("M03", "Grilled Salmon", "Main", 14.90), 2)
        self.order.add_item(
            MenuItem("B03", "Lemonade", "Drink", 3.20), 2)
        self.order.add_item(
            MenuItem("D02", "Chocolate Cake", "Dessert", 4.80), 2)

    def test_subtotal_tax_and_total(self):
        bill = Bill(self.order, 10)
        self.assertAlmostEqual(bill.subtotal(), 67.30)
        self.assertAlmostEqual(bill.tax(), 6.73)
        self.assertAlmostEqual(bill.tip(), 6.73)
        self.assertAlmostEqual(bill.total(), 80.76)

    def test_no_tip_when_percent_is_zero(self):
        bill = Bill(self.order, 0)
        self.assertAlmostEqual(bill.total(), 74.03)

    def test_negative_tip_raises_error(self):
        with self.assertRaises(InvalidTipPercent):
            Bill(self.order, -5)

    def test_tip_above_one_hundred_raises_error(self):
        with self.assertRaises(InvalidTipPercent):
            Bill(self.order, 150)

    def test_tax_rate_setter_rejects_invalid_value(self):
        bill = Bill(self.order, 0)
        with self.assertRaises(InvalidTaxRate):
            bill.set_tax_rate(1.5)


class SystemTests(unittest.TestCase):
    """Tests opening, changing, closing and logging orders."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.log_path = os.path.join(self.temp_dir.name, "sales_log.txt")
        self.system = RestaurantSystem(MENU_PATH, self.log_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_order_ids_increase(self):
        first = self.system.open_order(1)
        second = self.system.open_order(2)
        self.assertEqual(first.get_order_id(), "O001")
        self.assertEqual(second.get_order_id(), "O002")

    def test_invalid_table_does_not_use_up_an_order_id(self):
        with self.assertRaises(InvalidTableNumber):
            self.system.open_order(0)
        order = self.system.open_order(3)
        self.assertEqual(order.get_order_id(), "O001")

    def test_add_items_with_quantities(self):
        order = self.system.open_order(4)
        self.system.add_items_to_order(order.get_order_id(),
                                       [("M01", 2), ("B03", 1)])
        self.assertEqual(order.get_lines()["M01"][1], 2)
        self.assertEqual(order.get_lines()["B03"][1], 1)

    def test_bad_item_in_list_adds_nothing(self):
        order = self.system.open_order(4)
        with self.assertRaises(ItemNotFoundError):
            self.system.add_items_to_order(order.get_order_id(),
                                           [("M01", 1), ("Z99", 1)])
        self.assertTrue(order.is_empty())

    def test_unknown_order_raises_error(self):
        with self.assertRaises(OrderNotFoundError):
            self.system.find_order("O999")

    def test_closing_empty_order_raises_error(self):
        order = self.system.open_order(4)
        with self.assertRaises(EmptyOrderError):
            self.system.close_order(order.get_order_id())

    def test_closing_order_removes_it_and_logs_sale(self):
        order = self.system.open_order(4)
        self.system.add_items_to_order(order.get_order_id(), [("M01", 2)])
        bill = self.system.close_order(order.get_order_id(), 10)
        self.assertNotIn(order.get_order_id(), self.system.get_open_orders())
        self.assertAlmostEqual(bill.total(), 22.80)
        self.assertAlmostEqual(self.system.total_sales(), 22.80)

    def test_total_sales_is_zero_without_log(self):
        self.assertEqual(self.system.total_sales(), 0.0)

    def test_total_sales_adds_up_multiple_sales(self):
        first = self.system.open_order(1)
        self.system.add_items_to_order(first.get_order_id(), [("M01", 1)])
        self.system.close_order(first.get_order_id(), 0)
        second = self.system.open_order(2)
        self.system.add_items_to_order(second.get_order_id(), [("B02", 2)])
        self.system.close_order(second.get_order_id(), 0)
        self.assertAlmostEqual(self.system.total_sales(),
                               round(9.50 * 1.1 + 4.40 * 1.1, 2))


if __name__ == "__main__":
    unittest.main()
