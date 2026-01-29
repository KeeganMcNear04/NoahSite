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
   return render_template('originalgallery.html')

#This should eventually be the print gallery 
@app.route('/printgallery')
def printgallery():
   return render_template('printgallery.html')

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
   print(inventoryList)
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

@app.route("/add-to-cart", methods=["POST"])
def add_to_cart():
   get_guest()

   product_id = request.form["product_id"]
   cart = session.get("cart", {})

   cart[product_id] = cart.get(product_id, 0) + 1
   session["cart"] = cart

   return redirect(url_for("index"))


#This part makes it go. If you don't know how to let people connect by directing them to this host machine's external portforwarded ipv4 followed by the portforward :#, I dont know how you got in here
if __name__ == "__main__":
   startupCheck()
   serve(app, host="0.0.0.0", port= 8000)