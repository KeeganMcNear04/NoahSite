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


