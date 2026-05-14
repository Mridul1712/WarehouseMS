from flask import Flask, render_template, request
import sqlite3
from datetime import datetime
from flask import make_response
from reportlab.pdfgen import canvas
from io import BytesIO

app = Flask(__name__)

# DATABASE INITIALIZATION
def init_db():

    conn = sqlite3.connect('warehouse.db')

    # PRODUCTS TABLE
    conn.execute('''
    CREATE TABLE IF NOT EXISTS products(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sku TEXT,
        product_name TEXT,
        quantity INTEGER,
        shelf_location TEXT,
        entry_date TEXT
    )
    ''')

    # DISPATCH RECORDS TABLE
    conn.execute('''
    CREATE TABLE IF NOT EXISTS dispatch_records(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dispatch_type TEXT,
        document_number TEXT,
        customer_name TEXT,
        sku TEXT,
        quantity INTEGER,
        vehicle_no TEXT,
        transporter TEXT,
        dispatch_date TEXT
    )
    ''')

    conn.close()

init_db()

# DASHBOARD
@app.route('/')
def home():

    conn = sqlite3.connect('warehouse.db')

    cursor = conn.cursor()

    # PRODUCTS

    cursor.execute('SELECT * FROM products')

    products = cursor.fetchall()

    total_products = len(products)

    total_inventory_quantity = 0

    low_stock_count = 0

    old_stock_count = 0

    for product in products:

        quantity = product[3]

        total_inventory_quantity += quantity

        if quantity < 10:

            low_stock_count += 1

        entry_date = datetime.strptime(product[5], '%Y-%m-%d')

        aging_days = (datetime.now() - entry_date).days

        if aging_days > 30:

            old_stock_count += 1

    # TOTAL DISPATCHES

    cursor.execute('SELECT COUNT(*) FROM dispatch_records')

    total_dispatches = cursor.fetchone()[0]

    # MOST DISPATCHED SKU

    cursor.execute(
        '''
        SELECT sku, SUM(quantity) as total_qty
        FROM dispatch_records
        GROUP BY sku
        ORDER BY total_qty DESC
        LIMIT 1
        '''
    )

    top_sku_data = cursor.fetchone()

    if top_sku_data:

        most_dispatched_sku = top_sku_data[0]

    else:

        most_dispatched_sku = "N/A"

    conn.close()

    return render_template(
        'dashboard.html',
        total_products=total_products,
        total_inventory_quantity=total_inventory_quantity,
        low_stock_count=low_stock_count,
        old_stock_count=old_stock_count,
        total_dispatches=total_dispatches,
        most_dispatched_sku=most_dispatched_sku
    )

# ADD PRODUCT
@app.route('/add_product', methods=['GET', 'POST'])
def add_product():

    if request.method == 'POST':

        sku = request.form['sku']

        product_name = request.form['product_name']

        quantity = request.form['quantity']

        shelf_location = request.form['shelf_location']

        conn = sqlite3.connect('warehouse.db')

        conn.execute(
            '''
            INSERT INTO products
            (sku, product_name, quantity, shelf_location, entry_date)
            VALUES (?, ?, ?, ?, date('now'))
            ''',
            (sku, product_name, quantity, shelf_location)
        )

        conn.commit()

        conn.close()

        return "Product Added Successfully"

    return render_template('add_product.html')

# VIEW PRODUCTS + SEARCH
@app.route('/products')
def products():

    search = request.args.get('search')

    conn = sqlite3.connect('warehouse.db')

    cursor = conn.cursor()

    if search:

        cursor.execute(
            '''
            SELECT * FROM products
            WHERE sku LIKE ? OR product_name LIKE ?
            ''',
            (f'%{search}%', f'%{search}%')
        )

    else:

        cursor.execute('SELECT * FROM products')

    products_data = cursor.fetchall()

    updated_products = []

    for product in products_data:

        entry_date = datetime.strptime(product[5], '%Y-%m-%d')

        current_date = datetime.now()

        aging_days = (current_date - entry_date).days

        updated_products.append(product + (aging_days,))

    conn.close()

    return render_template(
        'products.html',
        products=updated_products
    )

# INWARD STOCK
@app.route('/inward', methods=['GET', 'POST'])
def inward():

    if request.method == 'POST':

        sku = request.form['sku']

        quantity = int(request.form['quantity'])

        conn = sqlite3.connect('warehouse.db')

        cursor = conn.cursor()

        cursor.execute(
            'UPDATE products SET quantity = quantity + ? WHERE sku = ?',
            (quantity, sku)
        )

        conn.commit()

        conn.close()

        return "Stock Updated Successfully"

    return render_template('inward.html')

# OUTWARD STOCK WITH VALIDATION
@app.route('/outward', methods=['GET', 'POST'])
def outward():

    if request.method == 'POST':

        sku = request.form['sku']

        quantity = int(request.form['quantity'])

        conn = sqlite3.connect('warehouse.db')

        cursor = conn.cursor()

        # CHECK STOCK

        cursor.execute(
            'SELECT quantity FROM products WHERE sku = ?',
            (sku,)
        )

        product = cursor.fetchone()

        # SKU NOT FOUND

        if product is None:

            conn.close()

            return "Product SKU Not Found"

        current_stock = product[0]

        # PREVENT NEGATIVE STOCK

        if quantity > current_stock:

            conn.close()

            return f"Insufficient Stock. Available Stock: {current_stock}"

        # UPDATE STOCK

        cursor.execute(
            'UPDATE products SET quantity = quantity - ? WHERE sku = ?',
            (quantity, sku)
        )

        conn.commit()

        conn.close()

        return "Stock Dispatched Successfully"

    return render_template('outward.html')

# DISPATCH MANAGEMENT
@app.route('/dispatch', methods=['GET', 'POST'])
def dispatch():

    if request.method == 'POST':

        dispatch_type = request.form['dispatch_type']

        customer_name = request.form['customer_name']

        sku = request.form['sku']

        quantity = request.form['quantity']

        vehicle_no = request.form['vehicle_no']

        transporter = request.form['transporter']

        current_date = datetime.now().strftime('%d-%m-%Y')

        conn = sqlite3.connect('warehouse.db')

        cursor = conn.cursor()

        # COUNT EXISTING RECORDS

        cursor.execute('SELECT COUNT(*) FROM dispatch_records')

        count = cursor.fetchone()[0] + 1

        # DYNAMIC DOCUMENT NUMBER

        if dispatch_type == "Invoice":

            document_number = f"INV-2026-{count:03}"

            template = 'invoice.html'

        elif dispatch_type == "Delivery Challan":

            document_number = f"CH-2026-{count:03}"

            template = 'challan.html'

        elif dispatch_type == "RGP":

            document_number = f"RGP-2026-{count:03}"

            template = 'rgp.html'

        elif dispatch_type == "NRGP":

            document_number = f"NRGP-2026-{count:03}"

            template = 'nrgp.html'

        # SAVE RECORD

        cursor.execute(
            '''
            INSERT INTO dispatch_records
            (
                dispatch_type,
                document_number,
                customer_name,
                sku,
                quantity,
                vehicle_no,
                transporter,
                dispatch_date
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''',
            (
                dispatch_type,
                document_number,
                customer_name,
                sku,
                quantity,
                vehicle_no,
                transporter,
                current_date
            )
        )

        conn.commit()

        conn.close()

        return render_template(
            template,
            document_number=document_number,
            current_date=current_date,
            customer_name=customer_name,
            sku=sku,
            quantity=quantity,
            vehicle_no=vehicle_no,
            transporter=transporter
        )

    return render_template('dispatch_form.html')

# DISPATCH HISTORY
@app.route('/dispatch_history')
def dispatch_history():

    conn = sqlite3.connect('warehouse.db')

    cursor = conn.cursor()

    cursor.execute('SELECT * FROM dispatch_records')

    records = cursor.fetchall()

    conn.close()

    return render_template(
        'dispatch_history.html',
        records=records
    )

@app.route('/download_pdf/<document_type>/<document_number>')
def download_pdf(document_type, document_number):

    buffer = BytesIO()

    pdf = canvas.Canvas(buffer)

    # TITLE

    pdf.setFont("Helvetica-Bold", 18)

    title = ""

    if document_type == "invoice":

        title = "TAX INVOICE"

    elif document_type == "challan":

        title = "DELIVERY CHALLAN"

    elif document_type == "ewaybill":

        title = "E-WAY BILL"

    elif document_type == "rgp":

        title = "RETURNABLE GATE PASS"

    elif document_type == "nrgp":

        title = "NON RETURNABLE GATE PASS"

    pdf.drawString(180, 800, title)

    # COMMON DETAILS

    pdf.setFont("Helvetica", 12)

    pdf.drawString(
        50,
        750,
        f"Document Number: {document_number}"
    )

    pdf.drawString(
        50,
        720,
        "C&S Electric Warehouse System"
    )

    # DOCUMENT SPECIFIC TEXT

    if document_type == "invoice":

        pdf.drawString(50, 680, "GST Applicable")

    elif document_type == "challan":

        pdf.drawString(50, 680, "Goods Dispatch Document")

    elif document_type == "ewaybill":

        pdf.drawString(50, 680, "Transport Movement Authorized")

    elif document_type == "rgp":

        pdf.drawString(50, 680, "Goods Expected To Return")

    elif document_type == "nrgp":

        pdf.drawString(50, 680, "Goods Not Expected To Return")

    pdf.drawString(
        50,
        620,
        "Authorized Signature"
    )

    pdf.save()

    buffer.seek(0)

    response = make_response(buffer.getvalue())

    response.headers['Content-Type'] = 'application/pdf'

    response.headers['Content-Disposition'] = (
        f'attachment; filename={document_number}.pdf'
    )

    return response

# RUN APP
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)