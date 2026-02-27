from flask import Flask, render_template, request, jsonify
from models import db, Package
import razorpay

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SECRET_KEY'] = 'cabgo_secret'

db.init_app(app)

with app.app_context():
    db.create_all()

from models import Package

# ✅ Default package auto insert
with app.app_context():
    if Package.query.count() == 0:
        pkg = Package(
            name="Chardham Yatra",
            price=34000,
            duration="10N/11D",
            is_active=True
        )
        db.session.add(pkg)
        db.session.commit()

# 👉 Replace with your Razorpay keys
RAZORPAY_KEY_ID = "YOUR_KEY"
RAZORPAY_KEY_SECRET = "YOUR_SECRET"

client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

@app.route("/")
def home():
    packages = Package.query.filter_by(is_active=True).all()
    return render_template("home.html", packages=packages)

@app.route("/chardham")
def chardham():
    package = Package.query.filter_by(name="Chardham Yatra").first()
    return render_template("chardham.html", package=package)

@app.route("/create-order", methods=["POST"])
def create_order():
    amount = int(request.form["amount"]) * 100
    order = client.order.create({
        "amount": amount,
        "currency": "INR",
        "payment_capture": 1
    })
    return jsonify(order)

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)