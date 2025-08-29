import sqlite3
import random
from datetime import datetime, timedelta

# Connect or create the SQLite database
conn = sqlite3.connect('company_operations.db')
cursor = conn.cursor()

# Drop tables if they already exist (to avoid duplicates when running multiple times)
cursor.execute("DROP TABLE IF EXISTS Order_Detail")
cursor.execute("DROP TABLE IF EXISTS Orders")
cursor.execute("DROP TABLE IF EXISTS Inventory")
cursor.execute("DROP TABLE IF EXISTS Finance")
cursor.execute("DROP TABLE IF EXISTS Products")
cursor.execute("DROP TABLE IF EXISTS Clients")

# Create tables
cursor.execute('''
CREATE TABLE IF NOT EXISTS Clients (
    client_id INTEGER PRIMARY KEY,
    name TEXT,
    segment TEXT,
    city TEXT
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS Products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT,
    category TEXT,
    unit_price REAL
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS Orders (
    order_id INTEGER PRIMARY KEY,
    client_id INTEGER,
    order_date TEXT,
    order_total REAL,
    sales_channel TEXT,
    FOREIGN KEY(client_id) REFERENCES Clients(client_id)
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS Order_Detail (
    detail_id INTEGER PRIMARY KEY,
    order_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    unit_price REAL,
    FOREIGN KEY(order_id) REFERENCES Orders(order_id),
    FOREIGN KEY(product_id) REFERENCES Products(product_id)
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS Inventory (
    inventory_id INTEGER PRIMARY KEY,
    product_id INTEGER,
    current_stock INTEGER,
    minimum_stock INTEGER,
    last_update TEXT,
    FOREIGN KEY(product_id) REFERENCES Products(product_id)
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS Finance (
    finance_id INTEGER PRIMARY KEY,
    date TEXT,
    revenue REAL,
    costs REAL,
    operating_expenses REAL,
    net_flow REAL
)
''')

conn.commit()

# -----------------------
# Sample data generation
# -----------------------

segments = ['SMB', 'Corporate', 'Retail']
cities = ['Santiago', 'Valparaíso', 'Concepción', 'Antofagasta', 'La Serena']
channels = ['Store', 'Online', 'Social Media']

# Realistic names for clients
first_names = ["Ignacio", "Maria", "Pedro", "Fernanda", "Carlos", "Camila", "Diego", "Valentina", "Jose", "Daniela"]
last_names = ["Gonzalez", "Munoz", "Rojas", "Diaz", "Perez", "Soto", "Contreras", "Silva", "Torres", "Morales"]

def random_client_name():
    return f"{random.choice(first_names)} {random.choice(last_names)}"

# Products organized by category
demo_products = {
    "Electronics": ["Notebook", "Smartphone", "Tablet", "Smartwatch", "Headphones"],
    "Food": ["Bread", "Milk", "Coffee", "Cheese", "Rice"],
    "Clothing": ["T-shirt", "Pants", "Jacket", "Sneakers", "Dress"],
    "Tools": ["Drill", "Hammer", "Saw", "Wrench", "Screwdriver"],
    "Toys": ["Lego", "Doll", "Ball", "Puzzle", "Toy Car"]
}

# -----------------------
# Insert Clients
# -----------------------
clients = [(i+1, random_client_name(), random.choice(segments), random.choice(cities)) for i in range(100)]
cursor.executemany('INSERT INTO Clients VALUES (?,?,?,?)', clients)
conn.commit()

# -----------------------
# Insert Products
# -----------------------
products = []
product_id = 1
for category, items in demo_products.items():
    for name in items:
        products.append((product_id, name, category, round(random.uniform(1000, 100000), 2)))
        product_id += 1

cursor.executemany('INSERT INTO Products VALUES (?,?,?,?)', products)
conn.commit()

# -----------------------
# Insert Inventory
# -----------------------
inventory = []
current_date = datetime.now().strftime('%Y-%m-%d')
for i in range(len(products)):
    inventory.append((
        i+1,
        i+1,
        random.randint(0, 1000),
        random.randint(50, 200),
        current_date
    ))

cursor.executemany('INSERT INTO Inventory VALUES (?,?,?,?,?)', inventory)
conn.commit()

# -----------------------
# Insert Orders and Order Details
# -----------------------
orders = []
order_details = []
order_id = 1
detail_id = 1
start_date = datetime.now() - timedelta(days=365)

for _ in range(500):
    client_id = random.randint(1, 100)
    order_date = (start_date + timedelta(days=random.randint(0, 365))).strftime('%Y-%m-%d')
    channel = random.choice(channels)

    # Temporary total = 0, will update later
    orders.append((order_id, client_id, order_date, 0, channel))

    # Each order will have between 1 and 5 products
    num_items = random.randint(1, 5)
    order_total = 0
    selected_products = random.sample(range(1, len(products)+1), num_items)

    for product_id in selected_products:
        quantity = random.randint(1, 10)
        cursor.execute('SELECT unit_price FROM Products WHERE product_id=?', (product_id,))
        unit_price = cursor.fetchone()[0]
        order_total += quantity * unit_price
        order_details.append((detail_id, order_id, product_id, quantity, unit_price))
        detail_id += 1

    # Update order total
    orders[-1] = (order_id, client_id, order_date, round(order_total, 2), channel)
    order_id += 1

cursor.executemany('INSERT INTO Orders VALUES (?,?,?,?,?)', orders)
cursor.executemany('INSERT INTO Order_Detail VALUES (?,?,?,?,?)', order_details)
conn.commit()

# -----------------------
# Insert Finance Data
# -----------------------
finance = []
for i in range(12):
    date = (start_date + timedelta(days=30*i)).strftime('%Y-%m-%d')
    revenue = round(random.uniform(1000000, 5000000), 2)
    costs = round(revenue * random.uniform(0.4, 0.7), 2)
    expenses = round(revenue * random.uniform(0.1, 0.3), 2)
    net_flow = revenue - costs - expenses
    finance.append((i+1, date, revenue, costs, expenses, net_flow))

cursor.executemany('INSERT INTO Finance VALUES (?,?,?,?,?,?)', finance)
conn.commit()

print("✅ Database created and populated successfully with realistic data.")

conn.close()
