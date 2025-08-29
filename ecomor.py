import sqlite3

#databse 
def create_tables():
    conn = sqlite3.connect("ecommerce.db")
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT
        )
    """)
   
    # Products table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price REAL,
            stock INTEGER
        )
    """)

    # Orders table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            total REAL,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(product_id) REFERENCES products(id)
        )
    """)

    # Insert default users (admin + customer)
    cursor.execute("INSERT OR IGNORE INTO users (username,password,role) VALUES ('admin','admin123','admin')")
    cursor.execute("INSERT OR IGNORE INTO users (username,password,role) VALUES ('ranjith','1234','customer')")

    conn.commit()
    conn.close()


def add_product():
    name = input("Enter product name: ")
    price = float(input("Enter product price: "))
    stock = int(input("Enter product stock: "))

    conn = sqlite3.connect("ecommerce.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO products (name,price,stock) VALUES (?,?,?)", (name, price, stock))
    conn.commit()
    conn.close()
    print("✅ Product added successfully!\n")

def view_products():
    conn = sqlite3.connect("ecommerce.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    conn.close()

    print("\n---- Product List ----")
    for p in products:
        print(f"ID: {p[0]} | {p[1]} | Price: {p[2]} | Stock: {p[3]}")
    print()

# ---------------- Customer Functions ----------------
def place_order(user_id):
    view_products()
    product_id = int(input("Enter product ID to buy: "))
    quantity = int(input("Enter quantity: "))

    conn = sqlite3.connect("ecommerce.db")
    cursor = conn.cursor()

    cursor.execute("SELECT price, stock FROM products WHERE id=?", (product_id,))
    product = cursor.fetchone()

    if product and product[1] >= quantity:
        total = product[0] * quantity
        cursor.execute("INSERT INTO orders (user_id, product_id, quantity, total) VALUES (?,?,?,?)",
                       (user_id, product_id, quantity, total))
        cursor.execute("UPDATE products SET stock=stock-? WHERE id=?", (quantity, product_id))
        conn.commit()
        print(f"✅ Order placed successfully! Total = {total}\n")
    else:
        print(" Not enough stock!\n")
    conn.close()

def view_orders(user_id):
    conn = sqlite3.connect("ecommerce.db")
    cursor = conn.cursor()
    cursor.execute("""SELECT o.id, p.name, o.quantity, o.total 
                      FROM orders o 
                      JOIN products p ON o.product_id=p.id 
                      WHERE o.user_id=?""", (user_id,))
    orders = cursor.fetchall()
    conn.close()

    print("\n---- Your Orders ----")
    for o in orders:
        print(f"OrderID: {o[0]} | Product: {o[1]} | Qty: {o[2]} | Total: {o[3]}")
    print()

# ---------------- Main Program ----------------
def login():
    username = input("Enter username: ")
    password = input("Enter password: ")

    conn = sqlite3.connect("ecommerce.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, role FROM users WHERE username=? AND password=?", (username, password))
    user = cursor.fetchone()
    conn.close()

    if user:
        print(f"\n✅ Welcome {username}! Role: {user[1]}\n")
        return user
    else:
        print(" Invalid login!\n")
        return None

def main():
    create_tables()
    print("==== E-COMMERCE SYSTEM ====")

    while True:
        print("1. Login\n2. Exit")
        choice = input("Choose: ")

        if choice == "1":
            user = login()
            if user:
                user_id, role = user
                if role == "admin":
                    while True:
                        print("1. Add Product\n2. View Products\n3. Logout")
                        ch = input("Choose: ")
                        if ch == "1":
                            add_product()
                        elif ch == "2":
                            view_products()
                        elif ch == "3":
                            break
                        else:
                            print(" Invalid choice!\n")
                else:  # customer
                    while True:
                        print("1. View Products\n2. Place Order\n3. View My Orders\n4. Logout")
                        ch = input("Choose: ")
                        if ch == "1":
                            view_products()
                        elif ch == "2":
                            place_order(user_id)
                        elif ch == "3":
                            view_orders(user_id)
                        elif ch == "4":
                            break
                        else:
                            print(" Invalid choice!\n")
        elif choice == "2":
            print(" Goodbye!")
            break
        else:
            print(" Invalid choice!\n")

if __name__ == "__main__":
    main()
