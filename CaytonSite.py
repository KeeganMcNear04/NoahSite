from flask import Flask, render_template, request, redirect, url_for, session, render_template_string
from waitress import serve
import uuid
from emailhandler import *
from imagehandler import *
from databasehandler import *


def get_guest():
   if "guest_id" not in session:
      session["guest_id"] = str(uuid.uuid4())
      session["cart"] = {}


#this is where the flask routes go. <Insert some snide comment about reading comprehension>
app = Flask(__name__)
app.secret_key = "artkey"
@app.route('/')

#This is the homepage. All of the following routes are tied to the html template in the templates folder
@app.route('/index')
def index():
   get_guest()
   cart = session.get("cart", {})
   imagenames = assembleGallery('static/styleimages')
   return render_template('index.html',imagenames = imagenames, foldername='../static/styleimages/')

#This should eventually be the contact/estimate form
@app.route('/contact')
def contact():
   return render_template('contact.html')

#This route takes the contact form input and routes it out via email
@app.route('/contactInput')
def contactInput():
   jobtype = str(request.args.get('jobtype'))
   emailaddress = str(request.args.get('email'))
   phone = str(request.args.get('phone'))
   datapass = [emailaddress, phone, jobtype]
   formatClientContact(datapass)
   return render_template('index.html')

#This should eventually be the original gallery page
@app.route('/originalgallery')
def originalgallery():
   inventoryList = viewAllInventory()
   return render_template('originalgallery.html', inventoryList=inventoryList)

#This should eventually be the print gallery 
@app.route('/printgallery')
def printgallery():
   inventoryList = viewAllInventory()
   return render_template('printgallery.html', inventoryList = inventoryList)

#This should eventually be the admin access
@app.route('/admin')
def admin():
   return render_template('admin.html')

@app.route('/calendar')
def calendar():
   return render_template('calendar.html')

#These control uploading items to the database

@app.route('/inventoryControl')
def inventoryControl():
   inventoryList = viewAllInventory()
   if inventoryList == None:
      addInventory('dummy',"123.jpeg", 1,1)
   inventoryList = viewAllInventory()
   return render_template('inventoryControl.html', inventoryList = inventoryList)

@app.route('/addItem', methods=['POST'])
def addItem():
   itemName = str(request.form.get('name'))
   itemPrice = float(request.form.get('price'))
   itemQuantity = str(request.form.get('quantity'))
   itemPhoto = request.files.get('file')
   itemType = str(request.form.get('type'))
   if itemPhoto == None:
      print("no photo")
   handleInventoryInput(itemName,itemPhoto,itemPrice,itemQuantity, itemType)
   return redirect(url_for('inventoryControl'))

#Ecommerce Control

@app.route("/add-to-cart-original", methods=["POST"])
def add_to_cart_original():
    get_guest()

    product_id = request.form.get("product_id")
    if not product_id:
        return redirect(url_for("originalgallery"))

    product_id = int(product_id)
    product_id_str = str(product_id)  # JSON-safe session key

    # Get current cart quantity
    cart = session.get("cart", {})
    current_qty_in_cart = cart.get(product_id_str, 0)

    # Get available stock
    available_qty = get_inventory_qty(product_id)

    # Prevent adding over stock
    if current_qty_in_cart >= available_qty:
        print(f"Cannot add more of item {product_id}, only {available_qty} available.")
        return redirect(url_for("originalgallery"))

    # Add to cart
    cart[product_id_str] = current_qty_in_cart + 1
    session["cart"] = cart

    return redirect(url_for("originalgallery"))

 
@app.route("/add-to-cart-print", methods=["POST"])
def add_to_cart_print():
    get_guest()

    product_id = request.form.get("product_id")
    if not product_id:
        return redirect(url_for("originalgallery"))

    product_id = int(product_id)
    product_id_str = str(product_id)  # JSON-safe session key

    # Get current cart quantity
    cart = session.get("cart", {})
    current_qty_in_cart = cart.get(product_id_str, 0)

    # Get available stock
    available_qty = get_inventory_qty(product_id)

    # Prevent adding over stock
    if current_qty_in_cart >= available_qty:
        print(f"Cannot add more of item {product_id}, only {available_qty} available.")
        return redirect(url_for("printgallery"))

    # Add to cart
    cart[product_id_str] = current_qty_in_cart + 1
    session["cart"] = cart

    return redirect(url_for("printgallery"))


@app.route("/validate-cart")
def validate_cart():
   cart = session.get("cart", {})
   updated = False

   for product_id_str, qty in list(cart.items()):
      product_id = int(product_id_str)
      available_qty = get_inventory_qty(product_id)

      # If cart quantity exceeds stock, adjust it
      if qty > available_qty:
         if available_qty > 0:
               cart[product_id_str] = available_qty
         else:
               del cart[product_id_str]  # remove completely if zero stock
         updated = True

   # Save updated cart
   session["cart"] = cart

   if updated:
      print("Cart updated to match available stock.")
   else:
      print("Cart is valid.")

   return redirect(url_for("originalgallery"))

@app.route("/checkout")
def checkout():
   cart = session.get("cart", {})
   if not cart:
      return redirect(url_for("originalgallery"))

   valid_cart = DBvalidate_cart(cart)
   if valid_cart != cart:
      # Cart has invalid items
      return redirect(url_for("checkout_error"))

   # Get item details for display (optional)
   conn = sqlite3.connect("inventoryDatabase.db")
   cursor = conn.cursor()
   items = []
   for product_id_str, qty in valid_cart.items():
      product_id = int(product_id_str)
      cursor.execute("SELECT id, name, price FROM inventory WHERE id = ?", (product_id,))
      row = cursor.fetchone()
      if row:
         items.append({
               "id": row[0],
               "name": row[1],
               "price": row[2],
               "qty": qty
         })
   conn.close()

   total = sum(item["price"] * item["qty"] for item in items)

   return render_template("checkout.html", items=items, total=total)

@app.route("/process-checkout", methods=["POST"])
def process_checkout():
   cart = session.get("cart", {})
   if not cart:
      return redirect(url_for("originalgallery"))

   # Revalidate cart before processing
   valid_cart = DBvalidate_cart(cart)
   if valid_cart != cart:
      return redirect(url_for("checkout_error"))

   # Here you would process payment (not implemented yet)
   # e.g., payment_success = process_payment(request.form)
   payment_success = True  # placeholder

   if not payment_success:
      return render_template("checkout_error.html", message="Payment failed")

   # Decrement inventory
   decrement_inventory(valid_cart)

   # Clear cart
   session.pop("cart", None)

   return render_template("checkout_success.html")

@app.route("/lookup", methods=["POST"])
def lookup():
   item = [
   int(request.form['id']),
   request.form['name'],
   request.form['image'],
   float(request.form['price']),
   int(request.form['qty']),
   request.form['type']
   ]
   print(searchItem(item))
   return redirect(url_for("admin"))


#This part makes it go. If you don't know how to let people connect by directing them to this host machine's external portforwarded ipv4 followed by the portforward :#, I dont know how you got in here
if __name__ == "__main__":
   startupCheck()
   serve(app, host="0.0.0.0", port= 8000)