import sqlite3
from pathlib import Path
import os
import time
import gc
import shutil
from werkzeug.utils import secure_filename

def checkConn():
    successfulConnection = None
    try:
        sqliteConnection = sqlite3.connect('inventoryDatabase.db')
        successfulConnection = True
    except sqlite3.Error as error:
        successfulConnection = False
    finally:
        if sqliteConnection:
            sqliteConnection.close()
        return successfulConnection
            
def initializeInventoryTable():
    TableAvail = None
    try:
        conn = None
        conn = sqlite3.connect("inventoryDatabase.db")
        cursor = conn.cursor()
        create_table_query = """
        CREATE TABLE IF NOT EXISTS Inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            imagename TEXT NOT NULL,
            price FLOAT NOT NULL,
            quantity INTEGER NOT NULL,
            type TEXT NOT NULL
        );
        """
        cursor.execute(create_table_query)
        conn.commit()
        TableAvail = True
    except sqlite3.Error as e:
        print(f"An error occurred: {e}")
        TableAvail = False
    finally:
        if conn:
            conn.close()
        return TableAvail
    
    
def verifyTable(tableName):
    conn = None
    conn = sqlite3.connect("inventoryDatabase.db")
    cursor = conn.cursor()
    query = "SELECT name FROM sqlite_master WHERE type='table' AND name=?;"
    cursor.execute(query, (tableName,))
    result = cursor.fetchone()
    if result != None:
        return True
    else:
        return False

def startupCheck():
    filepath = Path('inventoryDatabase.db')
    if filepath.is_file():
        pass
    else:
        connectionAvailable = checkConn()
        successfulTable = initializeInventoryTable()
    if verifyTable('Inventory') == True:
        return True
    else:
        tableavail = initializeInventoryTable()
    return tableavail

def addInventory(itemName, imageName, price, quantity, itemType):
    itemdata = (str(itemName), str(imageName), float(price), int(quantity), str(itemType))
    conn = sqlite3.connect('inventoryDatabase.db')
    cursor = conn.cursor()
    insert_query = '''
    INSERT INTO Inventory (name, imagename, price, quantity, type)
    VALUES(?,?,?,?,?)
    '''
    cursor.execute(insert_query,itemdata)
    conn.commit()
    conn.close()
    
def viewAllInventory():
    conn = sqlite3.connect('inventoryDatabase.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Inventory")
    results = cursor.fetchall()
    conn.close()
    return results

def handleInventoryInput(itemName, image, price, quantity,itemtype):
    imagename = secure_filename(image.filename)
    imagename.strip()
    image.save(os.path.join('static/inventoryphotos/'+imagename))
    addInventory(itemName,imagename,price,quantity,itemtype)

def grabType(itemType):
    conn = sqlite3.connect('inventoryDatabase.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * from Inventory WHERE type=?", (itemType,))
    results = cursor.fetchall()
    conn.close()
    return results


def searchItem(itemDetails):
    itemID = itemDetails[0]
    print(itemID)
    conn = sqlite3.connect('inventoryDatabase.db')
    cursor = conn.cursor()
    sql_query = '''
    SELECT * FROM inventory
    WHERE id = ?
    '''
    cursor.execute(sql_query, (itemID,))
    result = cursor.fetchone()
    conn.close()
    return(result)
    
    
def decItem(itemID, quantity):
    conn = sqlite3.connect('inventoryDatabase.db')
    cursor = conn.cursor()
    cursor.execute("SELECT quantity FROM inventory WHERE id = ?", (itemID,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return False
    current_qty = row[0]
    if current_qty < quantity:
        conn.close()
        return False
    new_qty = current_qty - quantity
    cursor.execute("UPDATE inventory SET quantity = ? WHERE id = ?", (new_qty, itemID))
    conn.commit()
    conn.close()
    return(True)


def get_inventory_qty(item_id):
    """Return current quantity of a product in the database."""
    conn = sqlite3.connect("inventoryDatabase.db")
    cursor = conn.cursor()
    cursor.execute("SELECT quantity FROM inventory WHERE id = ?", (item_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return row[0]
    return 0
    
def DBvalidate_cart(cart):
    """
    Check that all items in the cart are available in stock.
    Returns a dict of items that are valid.
    """
    valid_cart = {}
    for product_id_str, qty in cart.items():
        product_id = int(product_id_str)
        available_qty = get_inventory_qty(product_id)
        if available_qty >= qty:
            valid_cart[product_id_str] = qty
    return valid_cart

def decrement_inventory(cart):
    """
    Decrement the quantity of each item in the database.
    """
    conn = sqlite3.connect("inventoryDatabase.db")
    cursor = conn.cursor()
    for product_id_str, qty in cart.items():
        product_id = int(product_id_str)
        cursor.execute("SELECT quantity FROM inventory WHERE id = ?", (product_id,))
        row = cursor.fetchone()
        if row:
            new_qty = max(row[0] - qty, 0)
            cursor.execute("UPDATE inventory SET quantity = ? WHERE id = ?", (new_qty, product_id))
    conn.commit()
    conn.close()


