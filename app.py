from flask import Flask, render_template, redirect, url_for, session, request

app = Flask(__name__)
app.secret_key = "pocketshop_secret"

VENDORS = {
    1: {"id": 1, "name": "Electro Corner"},
    2: {"id": 2, "name": "Gadget Hub"},
    3: {"id": 3, "name": "Pocket Tech"}
}

PRODUCTS = [
    {"id": 1, "vendor_id": 1, "name": "Bluetooth Speaker", "price": 1699, "image": "images/bluetooth.jpeg"},
    {"id": 2, "vendor_id": 1, "name": "Smart Watch", "price": 2499, "image": "images/watch.jpeg"},
    {"id": 3, "vendor_id": 2, "name": "Pocket Power Bank", "price": 1999, "image": "images/powerbank.jpeg"},
    {"id": 4, "vendor_id": 2, "name": "Wireless Earbuds", "price": 2699, "image": "images/earbuds.jpeg"},
    {"id": 5, "vendor_id": 3, "name": "USB-C OTG", "price": 299, "image": "images/usb.jpeg"}
]

def get_product(pid):
    return next((p for p in PRODUCTS if p["id"] == pid), None)

def get_cart():
    """
    Safely retrieves the cart from the session. 
    Ensures it is a dictionary to avoid TypeErrors.
    """
    if "cart" not in session or not isinstance(session["cart"], dict):
        session["cart"] = {}
    return session["cart"]

@app.route("/")
def home():
    return render_template("index.html", vendors=VENDORS)

@app.route("/store/<int:vid>")
def store(vid):
    vendor = VENDORS.get(vid)
    if not vendor:
        return "Vendor not found", 404
    products = [p for p in PRODUCTS if p["vendor_id"] == vid]
    return render_template("store.html", vendor=vendor, products=products)

@app.route("/product/<int:pid>")
def product(pid):
    product = get_product(pid)
    if not product:
        return "Product not found", 404
    return render_template("product.html", product=product)

@app.route("/add-to-cart/<int:pid>")
def add_to_cart(pid):
    product = get_product(pid)
    if not product:
        return "Product not found", 404
    
    # Logic: Get the current cart dictionary
    cart = get_cart()
    pid_str = str(pid)
    
    if pid_str in cart:
        cart[pid_str]["qty"] += 1
    else:
        cart[pid_str] = {
            "id": product["id"],
            "name": product["name"],
            "price": product["price"],
            "image": product["image"],
            "qty": 1
        }
    
    # Save back to session and mark as modified
    session["cart"] = cart
    session.modified = True
    return redirect(url_for("cart"))

@app.route("/remove-from-cart/<int:pid>")
def remove_from_cart(pid):
    cart = get_cart()
    pid_str = str(pid)
    
    if pid_str in cart:
        cart[pid_str]["qty"] -= 1
        if cart[pid_str]["qty"] <= 0:
            del cart[pid_str]
            
    session["cart"] = cart
    session.modified = True
    return redirect(url_for("cart"))

@app.route("/cart")
def cart():
    cart_data = get_cart()
    cart_items = list(cart_data.values())
    total = sum(item["price"] * item["qty"] for item in cart_items)
    return render_template("cart.html", cart_items=cart_items, total=total)

@app.route("/payment", methods=["GET"])
def payment():
    if not get_cart():
        return redirect(url_for("home"))
    return render_template("payment.html")

@app.route("/checkout", methods=["POST"])
def checkout():
    if not get_cart():
        return redirect(url_for("home"))
    
    # Clear the cart after successful checkout
    session.pop("cart", None)
    return render_template("success.html")

if __name__ == "__main__":
    app.run(debug=True)