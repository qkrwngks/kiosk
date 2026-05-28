import data

def add():
    data.cart["count"] += 1
    data.cart["total"] += data.menu["price"]

def get_cart():
    return data.cart



