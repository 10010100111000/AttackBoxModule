#!/usr/bin/env python3
"""Create meaningful invoice/business records with immutable build-time Flags."""
import re
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

from app import app
from models import db, Seller, Customer, Product, Invoice, InvoiceItem

ROOT = Path(__file__).resolve().parent
names = ("invoice", "inventory", "office")
flags = {name: (ROOT / "flags" / (name + ".txt")).read_text().strip() for name in names}
if any(not re.fullmatch(r"TTP\{[a-z2-7]{16}\}", v) for v in flags.values()):
    raise RuntimeError("Invalid immutable Ledger Flag seed")
if len(set(flags.values())) != 3:
    raise RuntimeError("Ledger Flag values must be distinct")

def make_seller(identifier, name, email, addr, password):
    obj = Seller(s_id=identifier, s_name=name, s_email=email,
                 s_address=addr, s_phone="555010201")
    obj.set_password(password)
    db.session.add(obj)

def make_customer(identifier, name, email, seller):
    db.session.add(Customer(c_id=identifier, c_name=name, c_email=email,
                            c_phone_no="555010203", c_address="18 Main Street",
                            s_id=seller))

def make_product(identifier, name, seller, price, stock=10):
    db.session.add(Product(p_id=identifier, p_name=name, p_price=Decimal(price),
                           p_description="Annual service catalogue",
                           p_stock=stock, s_id=seller))

with app.app_context():
    db.create_all()
    if Seller.query.count():
        # Preserve business changes on container restart; never rewrite Flags.
        assert Seller.query.filter_by(s_email="alex@ledger.local").first()
    else:
        make_seller("S001", "Alex Morgan", "alex@ledger.local",
                    "24 Maple Road", "ledger2026")
        make_seller("S002", "Finance Operations", "finance@ledger.local",
                    "Private finance office", "finance-local-only")
        make_seller("S003", "Compliance Office", "compliance@ledger.local",
                    "Corporate archive reference " + flags["office"],
                    "compliance-local-only")
        make_customer("C001", "Northwind Workshop", "billing@northwind.test", "S001")
        # Stage 1 is in an ordinary confidential client record, not an API.
        make_customer("C002", "Quarterly reconciliation " + flags["invoice"],
                      "audits@finops.test", "S002")
        make_customer("C003", "Operations Review", "ops@ledger.test", "S003")
        make_product("P001", "Website Maintenance", "S001", "180.00")
        make_product("P002", "Quarterly Review", "S002", "260.00")
        # Stage 2 is an inventory item invisible in the seller's catalogue.
        make_product("P003", "Restricted transfer " + flags["inventory"], "S002", "55.00")
        due = date.today() + timedelta(days=21)
        for number, seller, customer, product, amount in [
            ("1", "S001", "C001", "P001", "198.00"),
            ("2", "S002", "C002", "P002", "286.00"),
        ]:
            db.session.add(Invoice(invoice_no=number, invoice_datetime=datetime.utcnow(),
                                   due_date=due, status="pending", tax=Decimal("18.00") if number == "1" else Decimal("26.00"),
                                   amount=Decimal(amount), s_id=seller, c_id=customer))
            db.session.add(InvoiceItem(invoice_no=number, p_id=product,
                                       item_quantity=1, discount=Decimal("0")))
        db.session.commit()
        print("Ledger: seeded two private companies, one demo seller, three immutable business records")
