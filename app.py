from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///shop.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    orders = db.relationship('Order', back_populates='user')


class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    products = db.relationship('Product', back_populates='category')


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))
    category = db.relationship('Category', back_populates='products')
    inventory = db.relationship('Inventory', back_populates='product', uselist=False)


class Inventory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quantity = db.Column(db.Integer, nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), unique=True)
    product = db.relationship('Product', back_populates='inventory')


order_product = db.Table(
    'order_product',
    db.Column('order_id', db.Integer, db.ForeignKey('order.id')),
    db.Column('product_id', db.Integer, db.ForeignKey('product.id'))
)


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    user = db.relationship('User', back_populates='orders')
    products = db.relationship('Product', secondary=order_product)


with app.app_context():
    db.create_all()


@app.route('/')
def home():
    return "ORM running"


@app.route('/add-data')
def add_data():
    nij = User.query.filter_by(name="Nij").first()
    if not nij:
        nij = User(name="Nij")
        db.session.add(nij)
    
    john = User.query.filter_by(name="John").first()
    if not john:
        john = User(name="John")
        db.session.add(john)

    category = Category.query.filter_by(name="Electronics").first()
    if not category:
        category = Category(name="Electronics")
        db.session.add(category)

    phone = Product.query.filter_by(name="Phone", category=category).first()
    if not phone:
        phone = Product(name="Phone", price=15000, category=category)
        db.session.add(phone)
    if not phone.inventory:
        inv = Inventory(quantity=10, product=phone)
        db.session.add(inv)

    laptop = Product.query.filter_by(name="Laptop", category=category).first()
    if not laptop:
        laptop = Product(name="Laptop", price=60000, category=category)
        db.session.add(laptop)
    if not laptop.inventory:
        inv = Inventory(quantity=5, product=laptop)
        db.session.add(inv)

    headphones = Product.query.filter_by(name="Headphones", category=category).first()
    if not headphones:
        headphones = Product(name="Headphones", price=4000, category=category)
        db.session.add(headphones)
    if not headphones.inventory:
        inv = Inventory(quantity=15, product=headphones)
        db.session.add(inv)

    lenavolaptop = Product.query.filter_by(name="LenavoLaptop", category=category).first()
    if not lenavolaptop:
        lenavolaptop = Product(name="LenavoLaptop", price=70000, category=category)
        db.session.add(lenavolaptop)
    if not lenavolaptop.inventory:
        inv = Inventory(quantity=3, product=lenavolaptop)
        db.session.add(inv)
    


    order1 = Order.query.filter_by(user=nij).first()
    if not order1:
        order1 = Order(user=nij)
        order1.products.extend([phone, laptop])
        db.session.add(order1)

    order2 = Order.query.filter_by(user=john).first()
    if not order2:
        order2 = Order(user=john)
        order2.products.append(headphones)
        db.session.add(order2)

    
    db.session.commit()
    return "Sample data added (no duplicates)"




@app.route('/orders')
def orders():
    orders = Order.query.all()
    return jsonify([
        {
            "order_id": o.id,
            "user": o.user.name,
            "products": [p.name for p in o.products]
        }
        for o in orders
    ])


if __name__ == '__main__':
    app.run(debug=True)