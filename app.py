# ------------------------------------------------------------
# Simple Inventory & Billing Management System (Console-Based)
# Author : Your Name
# Date   : Automatically displays current date & time
# ------------------------------------------------------------

import csv
import os
from datetime import datetime

PRODUCT_FILE = "products.csv"
SALES_FILE = "sales.csv"


# --------------------------- Utility Functions ---------------------------

def load_products():
    """Load products from CSV file into a dictionary."""
    products = {}
    if os.path.exists(PRODUCT_FILE):
        with open(PRODUCT_FILE, newline='') as file:
            reader = csv.DictReader(file)
            for row in reader:
                products[row['ProductID']] = {
                    'name': row['Name'],
                    'price': float(row['Price']),
                    'stock': int(row['Stock'])
                }
    return products


def save_products(products):
    """Save updated product data to CSV file."""
    with open(PRODUCT_FILE, 'w', newline='') as file:
        fieldnames = ['ProductID', 'Name', 'Price', 'Stock']
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for pid, data in products.items():
            writer.writerow({
                'ProductID': pid,
                'Name': data['name'],
                'Price': data['price'],
                'Stock': data['stock']
            })


def record_sale(date, pid, name, quantity, total):
    """Append a single sale entry to the sales.csv file."""
    new_file = not os.path.exists(SALES_FILE)
    with open(SALES_FILE, 'a', newline='') as file:
        writer = csv.writer(file)
        if new_file:
            writer.writerow(['Date', 'ProductID', 'ProductName', 'Quantity', 'Total'])
        writer.writerow([date, pid, name, quantity, total])


# --------------------------- Product Management ---------------------------

def add_product(products):
    pid = input("Enter new Product ID: ")
    if pid in products:
        print("⚠️ Product ID already exists!")
        return

    name = input("Enter product name: ")
    price = float(input("Enter price: "))
    stock = int(input("Enter stock quantity: "))

    products[pid] = {'name': name, 'price': price, 'stock': stock}
    save_products(products)
    print("✅ Product added successfully!")


def update_product(products):
    pid = input("Enter Product ID to update: ")
    if pid not in products:
        print("❌ Product not found.")
        return

    product = products[pid]
    print(f"Updating {product['name']} (Leave blank to keep current value)")
    new_name = input(f"New name [{product['name']}]: ") or product['name']
    new_price = input(f"New price [{product['price']}]: ") or product['price']
    new_stock = input(f"New stock [{product['stock']}]: ") or product['stock']

    product['name'] = new_name
    product['price'] = float(new_price)
    product['stock'] = int(new_stock)

    save_products(products)
    print("✅ Product updated successfully!")


def delete_product(products):
    pid = input("Enter Product ID to delete: ")
    if pid not in products:
        print("❌ Product not found.")
        return

    confirm = input(f"Are you sure you want to delete {products[pid]['name']}? (y/n): ").lower()
    if confirm == 'y':
        del products[pid]
        save_products(products)
        print("🗑️ Product deleted.")
    else:
        print("❎ Deletion cancelled.")


def search_product(products):
    keyword = input("Enter Product ID or Name to search: ").lower()
    found = False

    for pid, data in products.items():
        if keyword in pid.lower() or keyword in data['name'].lower():
            print(f"🆔 {pid} | {data['name']} | ₹{data['price']} | Stock: {data['stock']}")
            found = True

    if not found:
        print("⚠️ No matching product found.")


# --------------------------- Order Processing ---------------------------

def process_order(products):
    cart = []
    total = 0

    while True:
        pid = input("Enter Product ID to add (or 'done' to finish): ").strip().lower()
        if pid == 'done':
            break
        if pid not in products:
            print("❌ Invalid Product ID.")
            continue

        quantity = int(input("Enter quantity: "))
        if quantity > products[pid]['stock']:
            print("⚠️ Not enough stock available.")
            continue

        subtotal = products[pid]['price'] * quantity
        cart.append((pid, products[pid]['name'], quantity, subtotal))
        total += subtotal
        print(f"✅ Added {products[pid]['name']} x{quantity} to cart.")

    if not cart:
        print("🛒 Cart is empty!")
        return

    discount = float(input("Enter discount percentage (0 for none): "))
    discount_amount = total * discount / 100
    grand_total = total - discount_amount
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print("\n========= CUSTOMER BILL =========")
    print(f"Date & Time: {current_time}")
    print("---------------------------------")
    for pid, name, qty, subtotal in cart:
        print(f"{name} (x{qty}) - ₹{subtotal:.2f}")
    print("---------------------------------")
    print(f"Subtotal: ₹{total:.2f}")
    print(f"Discount: ₹{discount_amount:.2f}")
    print(f"Grand Total: ₹{grand_total:.2f}")
    print("=================================\n")

    # Update stock & record sales
    for pid, name, qty, subtotal in cart:
        products[pid]['stock'] -= qty
        record_sale(datetime.now().strftime("%Y-%m-%d"), pid, name, qty, subtotal)
    save_products(products)

    save_bill(cart, total, discount_amount, grand_total, current_time)


# --------------------------- Billing ---------------------------

def save_bill(cart, total, discount, grand_total, current_time):
    """Save bill as .txt or .csv file with date and time."""
    choice = input("Save bill as (1) Text file, (2) CSV file, (0) Skip: ")
    if choice == '0':
        return

    filename = f"bill_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    if choice == '1':
        with open(filename + ".txt", "w") as f:
            f.write("========== CUSTOMER BILL ==========\n")
            f.write(f"Date & Time: {current_time}\n\n")
            for pid, name, qty, subtotal in cart:
                f.write(f"{name} (x{qty}) - ₹{subtotal:.2f}\n")
            f.write("\n---------------------------------\n")
            f.write(f"Subtotal: ₹{total:.2f}\n")
            f.write(f"Discount: ₹{discount:.2f}\n")
            f.write(f"Grand Total: ₹{grand_total:.2f}\n")
        print(f"💾 Bill saved as {filename}.txt")

    elif choice == '2':
        with open(filename + ".csv", "w", newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["ProductID", "ProductName", "Quantity", "Subtotal"])
            for pid, name, qty, subtotal in cart:
                writer.writerow([pid, name, qty, subtotal])
            writer.writerow([])
            writer.writerow(["Subtotal", total])
            writer.writerow(["Discount", discount])
            writer.writerow(["Grand Total", grand_total])
            writer.writerow(["Date & Time", current_time])
        print(f"💾 Bill saved as {filename}.csv")


# --------------------------- Reports ---------------------------

def view_sales_report():
    today = datetime.now().strftime("%Y-%m-%d")
    total_sales = 0
    if os.path.exists(SALES_FILE):
        with open(SALES_FILE, newline='') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row['Date'] == today:
                    total_sales += float(row['Total'])
    print(f"📊 Total Sales for {today}: ₹{total_sales:.2f}")


def check_low_stock(products):
    threshold = int(input("Enter stock threshold: "))
    print("\n⚠️ Low Stock Products:")
    for pid, data in products.items():
        if data['stock'] <= threshold:
            print(f"{pid} | {data['name']} | Stock: {data['stock']}")
    print()


# --------------------------- Main Menu ---------------------------

def main():
    products = load_products()

    while True:
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print("\n=====================================")
        print(" INVENTORY MANAGEMENT SYSTEM")
        print(f" 🕒 {current_time}")
        print("=====================================")
        print("1. Add Product")
        print("2. Update Product")
        print("3. Delete Product")
        print("4. Search Product")
        print("5. Process Order")
        print("6. View Today’s Sales")
        print("7. Check Low Stock")
        print("0. Exit")
        print("=====================================")

        choice = input("Enter your choice: ")

        if choice == '1': add_product(products)
        elif choice == '2': update_product(products)
        elif choice == '3': delete_product(products)
        elif choice == '4': search_product(products)
        elif choice == '5': process_order(products)
        elif choice == '6': view_sales_report()
        elif choice == '7': check_low_stock(products)
        elif choice == '0':
            print("👋 Exiting... Have a great day!")
            break
        else:
            print("❌ Invalid choice! Please try again.")


# --------------------------- Entry Point ---------------------------

if __name__ == "__main__":
    main()
