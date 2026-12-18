from restaurant.exceptions import RestaurantError
from restaurant.system import RestaurantSystem

MENU_PATH = "data/menu.csv"
SALES_LOG_PATH = "data/sales_log.txt"

MENU_OPTIONS = """
1. Show menu
2. Open new order (table and items)
3. Add items to existing order
4. Remove item from order
5. View order
6. Close order and print bill
7. List open orders
8. Show total sales
0. Exit"""


def ask_text(prompt):
    return input(prompt).strip()


def ask_int(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Please enter a whole number.")


def ask_float(prompt):
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Please enter a number.")


def ask_quantity(prompt):
    while True:
        quantity = ask_int(prompt)
        if quantity >= 1:
            return quantity
        print("Quantity must be at least 1.")


def parse_item_ids(raw):
    """Turns text such as 'm01, b03' into a list of item IDs
    in capital letters."""
    return [part.strip().upper() for part in raw.split(",") if part.strip()]


def collect_selections(system, item_ids):
    """Checks each item ID, then asks for a quantity for each one."""
    items = [system.get_menu().find_item(item_id) for item_id in item_ids]
    selections = []
    for item in items:
        quantity = ask_quantity(
            f"Quantity for {item.get_item_id()} ({item.get_name()}): ")
        selections.append((item.get_item_id(), quantity))
    return selections


def show_menu(system):
    for item in system.get_menu().all_items():
        print(item)


def open_order(system):
    table = ask_int("Table number: ")
    item_ids = parse_item_ids(
        ask_text("Items (e.g. M01, M03, B03), or press Enter to skip: "))
    selections = collect_selections(system, item_ids) if item_ids else []
    order = system.open_order(table)
    print(f"\nOrder {order.get_order_id()} opened for table {table}.")
    if selections:
        system.add_items_to_order(order.get_order_id(), selections)
        print(f"Added {len(selections)} item(s) to order "
              f"{order.get_order_id()}.")


def add_items(system):
    order_id = ask_text("Order ID: ")
    system.find_order(order_id)
    item_ids = parse_item_ids(
        ask_text("Item IDs separated by commas (e.g. M01, M03, B03): "))
    if not item_ids:
        print("No item IDs entered.")
        return
    selections = collect_selections(system, item_ids)
    system.add_items_to_order(order_id, selections)
    print(f"Added {len(selections)} item(s) to order {order_id}.")


def remove_item(system):
    order_id = ask_text("Order ID: ")
    item_id = ask_text("Item ID: ").upper()
    quantity = ask_int("Quantity to remove: ")
    system.remove_item_from_order(order_id, item_id, quantity)
    print("Item removed.")


def view_order(system):
    order = system.find_order(ask_text("Order ID: "))
    print(f"Order {order.get_order_id()} | Table {order.get_table_number()}")
    lines = order.describe()
    if not lines:
        print("(empty)")
    for line in lines:
        print(line)
    print(f"Subtotal: ${order.subtotal():.2f}")


def close_order(system):
    order_id = ask_text("Order ID: ")
    tip = ask_float("Tip percent (for example 10): ")
    bill = system.close_order(order_id, tip)
    print(bill.receipt())


def list_open(system):
    orders = system.list_open_orders()
    if not orders:
        print("No open orders.")
    for order in orders:
        print(f"{order.get_order_id()} | table {order.get_table_number()} | "
              f"{len(order.get_lines())} line(s)")


def show_sales(system):
    print(f"Total sales logged: ${system.total_sales():.2f}")


ACTIONS = {
    "1": show_menu,
    "2": open_order,
    "3": add_items,
    "4": remove_item,
    "5": view_order,
    "6": close_order,
    "7": list_open,
    "8": show_sales,
}


def main():
    """Starts the system and runs the menu until the user chooses Exit."""
    try:
        system = RestaurantSystem(MENU_PATH, SALES_LOG_PATH)
    except (FileNotFoundError, ValueError, RestaurantError) as error:
        print(f"Could not start the system: {error}")
        return

    while True:
        print()
        print(MENU_OPTIONS)
        choice = ask_text("Choose an option: ")
        if choice == "0":
            print("Goodbye!")
            break
        action = ACTIONS.get(choice)
        if action is None:
            print("Unknown option, please try again.")
            continue
        try:
            action(system)
        except RestaurantError as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
