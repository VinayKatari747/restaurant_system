class RestaurantError(Exception):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Restaurant error: " + str(self.value)

    def get_value(self):
        return self.value

    def set_value(self, new_value):
        self.value = new_value


class InvalidItemId(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid item ID: " + str(self.value)


class InvalidName(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid name: " + str(self.value)


class InvalidCategory(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid category: " + str(self.value)


class InvalidPrice(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid price: " + str(self.value)


class InvalidMenuItems(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid menu items: " + str(self.value)


class InvalidOrderId(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid order ID: " + str(self.value)


class InvalidTableNumber(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid table number: " + str(self.value)


class InvalidOrderLines(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid order lines: " + str(self.value)


class InvalidOrder(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid order: " + str(self.value)


class InvalidTaxRate(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid tax rate: " + str(self.value)


class InvalidTipPercent(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid tip percent: " + str(self.value)


class InvalidMenu(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid menu: " + str(self.value)


class InvalidSalesLogPath(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid sales log path: " + str(self.value)


class InvalidOpenOrders(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid open orders: " + str(self.value)


class InvalidOrderCounter(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid order counter: " + str(self.value)


class ItemNotFoundError(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Menu item not found: " + str(self.value)


class OrderNotFoundError(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Order not found: " + str(self.value)


class InvalidQuantityError(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Invalid quantity: " + str(self.value)


class EmptyOrderError(RestaurantError):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return "Cannot close an empty order: " + str(self.value)
