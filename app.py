from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'erp.db')

app = Flask(__name__)
# allow overriding via environment for tests / deployment
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'change-me-to-a-random-secret')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///' + DB_PATH)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120))
    phone = db.Column(db.String(50))
    address = db.Column(db.String(250))

class InventoryItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    sku = db.Column(db.String(80))
    quantity = db.Column(db.Integer, default=0)
    price = db.Column(db.Float, default=0.0)

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.String(500))

class Invoice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'))
    date = db.Column(db.DateTime, default=datetime.utcnow)
    total = db.Column(db.Float, default=0.0)
    customer = db.relationship('Customer', backref=db.backref('invoices', lazy=True))

class InvoiceItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey('invoice.id'))
    item_name = db.Column(db.String(200))
    quantity = db.Column(db.Integer)
    price = db.Column(db.Float)
    invoice = db.relationship('Invoice', backref=db.backref('items', lazy=True))

def create_default_user():
    if not User.query.filter_by(username='admin').first():
        u = User(username='admin')
        u.set_password('admin')
        db.session.add(u)
        db.session.commit()
        print('Created default user: admin / admin')

# Utils
def create_default_user():
    if not User.query.filter_by(username='admin').first():
        u = User(username='admin')
        u.set_password('admin')
        db.session.add(u)
        db.session.commit()
        print('Created default user: admin / admin')

# Routes
def setup():
    # Create database tables and default user. Called explicitly at startup
    db.create_all()
    create_default_user()

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            return redirect(url_for('dashboard'))
        flash('Invalid username or password', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    total_customers = Customer.query.count()
    total_items = InventoryItem.query.count()
    total_expenses = db.session.query(db.func.sum(Expense.amount)).scalar() or 0
    total_sales = db.session.query(db.func.sum(Invoice.total)).scalar() or 0
    recent_invoices = Invoice.query.order_by(Invoice.date.desc()).limit(5).all()
    return render_template('dashboard.html',
                           total_customers=total_customers,
                           total_items=total_items,
                           total_expenses=total_expenses,
                           total_sales=total_sales,
                           recent_invoices=recent_invoices)

# API endpoints for charts
@app.route('/api/sales_data')
def sales_data():
    # return invoice totals grouped by date (day)
    rows = db.session.query(db.func.strftime('%Y-%m-%d', Invoice.date).label('day'), db.func.sum(Invoice.total)).group_by('day').order_by('day').all()
    data = {r[0]: r[1] for r in rows}
    return jsonify(data)

@app.route('/api/expenses_data')
def expenses_data():
    rows = db.session.query(db.func.strftime('%Y-%m-%d', Expense.date).label('day'), db.func.sum(Expense.amount)).group_by('day').order_by('day').all()
    data = {r[0]: r[1] for r in rows}
    return jsonify(data)

# Inventory CRUD
@app.route('/inventory')
def inventory_list():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    items = InventoryItem.query.all()
    return render_template('inventory.html', items=items)

@app.route('/inventory/add', methods=['POST'])
def inventory_add():
    name = request.form.get('name')
    sku = request.form.get('sku')
    quantity = int(request.form.get('quantity') or 0)
    price = float(request.form.get('price') or 0)
    it = InventoryItem(name=name, sku=sku, quantity=quantity, price=price)
    db.session.add(it)
    db.session.commit()
    flash('Inventory item added', 'success')
    return redirect(url_for('inventory_list'))

@app.route('/inventory/delete/<int:item_id>')
def inventory_delete(item_id):
    it = InventoryItem.query.get_or_404(item_id)
    db.session.delete(it)
    db.session.commit()
    flash('Item deleted', 'warning')
    return redirect(url_for('inventory_list'))

# Customers CRUD
@app.route('/customers')
def customers_list():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    customers = Customer.query.all()
    return render_template('customers.html', customers=customers)

@app.route('/customers/add', methods=['POST'])
def customers_add():
    name = request.form.get('name')
    email = request.form.get('email')
    phone = request.form.get('phone')
    address = request.form.get('address')
    c = Customer(name=name, email=email, phone=phone, address=address)
    db.session.add(c)
    db.session.commit()
    flash('Customer added', 'success')
    return redirect(url_for('customers_list'))

@app.route('/customers/delete/<int:cust_id>')
def customers_delete(cust_id):
    c = Customer.query.get_or_404(cust_id)
    db.session.delete(c)
    db.session.commit()
    flash('Customer deleted', 'warning')
    return redirect(url_for('customers_list'))

# Expenses CRUD
@app.route('/expenses')
def expenses_list():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    expenses = Expense.query.order_by(Expense.date.desc()).all()
    return render_template('expenses.html', expenses=expenses)

@app.route('/expenses/add', methods=['POST'])
def expenses_add():
    title = request.form.get('title')
    amount = float(request.form.get('amount') or 0)
    notes = request.form.get('notes')
    e = Expense(title=title, amount=amount, notes=notes)
    db.session.add(e)
    db.session.commit()
    flash('Expense recorded', 'success')
    return redirect(url_for('expenses_list'))

@app.route('/expenses/delete/<int:exp_id>')
def expenses_delete(exp_id):
    e = Expense.query.get_or_404(exp_id)
    db.session.delete(e)
    db.session.commit()
    flash('Expense deleted', 'warning')
    return redirect(url_for('expenses_list'))

# Billing / Invoices
@app.route('/billing')
def billing_list():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    invoices = Invoice.query.order_by(Invoice.date.desc()).all()
    return render_template('billing.html', invoices=invoices)

@app.route('/billing/new', methods=['GET','POST'])
def billing_new():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        customer_id = int(request.form.get('customer_id'))
        item_names = request.form.getlist('item_name')
        quantities = request.form.getlist('quantity')
        prices = request.form.getlist('price')
        invoice = Invoice(customer_id=customer_id)
        db.session.add(invoice)
        total = 0.0
        for name, q, p in zip(item_names, quantities, prices):
            qn = int(q or 0)
            pn = float(p or 0)
            if qn <= 0:
                continue
            it = InvoiceItem(invoice=invoice, item_name=name, quantity=qn, price=pn)
            db.session.add(it)
            total += qn * pn
        invoice.total = total
        db.session.commit()
        flash('Invoice created (Total: {:.2f})'.format(total), 'success')
        return redirect(url_for('billing_list'))
    customers = Customer.query.all()
    items = InventoryItem.query.all()
    return render_template('invoice.html', customers=customers, items=items)

@app.route('/invoice/<int:invoice_id>')
def invoice_view(invoice_id):
    inv = Invoice.query.get_or_404(invoice_id)
    return render_template('invoice_view.html', invoice=inv)

if __name__ == '__main__':
    # initialize DB and default data within app context
    with app.app_context():
        setup()

    app.run(debug=True)
