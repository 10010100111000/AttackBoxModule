"""Market Street Kitchen: realistic restaurant ordering and loyalty workflows."""
from __future__ import annotations
import json, os
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from functools import wraps
from pathlib import Path
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_login import LoginManager, UserMixin, current_user, login_required, login_user, logout_user
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from jinja2 import DictLoader
from sqlalchemy import event, func, text
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()
TEMPLATES = {
"base.html": r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{% block title %}Market Street Kitchen{% endblock %} · Market Street Kitchen</title><style>
:root{color-scheme:light;--ink:#24231f;--muted:#756f65;--line:#e8dfd2;--paper:#faf7f1;--orange:#a64c22;--cream:#f6eadb}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.55 Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--orange);text-decoration:none}a:hover{text-decoration:underline}.shell{max-width:1080px;margin:auto;padding:0 24px}
header{background:#fff;border-bottom:1px solid var(--line)}.top{min-height:70px;display:flex;align-items:center;justify-content:space-between;gap:20px}.brand{font-weight:850;font-size:21px;color:var(--ink)}.brand span{color:var(--orange)}nav{display:flex;gap:17px;align-items:center;flex-wrap:wrap}nav a{font-size:14px;color:#554b40}
main{padding:32px 0 70px}.hero{padding:34px;border-radius:18px;background:linear-gradient(125deg,#f4e5d4,#fff);border:1px solid var(--line);margin-bottom:26px}.eyebrow{text-transform:uppercase;letter-spacing:1.4px;font-size:11px;font-weight:800;color:var(--orange)}h1{font-size:34px;line-height:1.15;letter-spacing:-1px;margin:8px 0 12px}h2{font-size:22px;margin:0 0 14px}h3{font-size:17px;margin:0 0 8px}.muted{color:var(--muted)}.small{font-size:13px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px}.card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:20px}.price{font-size:21px;font-weight:800;margin:10px 0}.pill{display:inline-block;border-radius:999px;padding:4px 9px;background:var(--cream);color:var(--orange);font-size:11px;font-weight:800}.btn,button{display:inline-block;border:0;border-radius:9px;padding:10px 15px;background:var(--orange);color:#fff;font-weight:700;font-size:14px;cursor:pointer}.btn.secondary,button.secondary{background:#f4eee5;color:#554b40;border:1px solid var(--line)}.row{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}.form{display:grid;gap:12px;max-width:600px}.field{display:grid;gap:5px}label{font-size:13px;font-weight:700;color:#554b40}input,select{width:100%;border:1px solid #d7cbbb;border-radius:8px;padding:10px 11px;background:#fff;color:var(--ink);font:inherit}input[type=number]{max-width:110px}table{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden}th,td{text-align:left;padding:12px 14px;border-bottom:1px solid var(--line);vertical-align:top}th{font-size:12px;text-transform:uppercase;letter-spacing:.7px;color:var(--muted);background:#fbf8f3}tr:last-child td{border-bottom:0}.notice{padding:12px 15px;border-radius:10px;background:#fff5e5;border:1px solid #efd8b4;margin:0 0 12px}.notice.success{background:#edf7ed;border-color:#cfe4ce}.notice.error{background:#fff0ed;border-color:#f0c9c3}.section{margin-top:26px}.content{white-space:pre-wrap;background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px}.footer{color:var(--muted);font-size:12px;padding:20px 0;border-top:1px solid var(--line)}
@media(max-width:680px){.shell{padding:0 15px}.top{align-items:flex-start;padding:16px 0;flex-direction:column}nav{gap:10px 13px}main{padding-top:22px}h1{font-size:28px}.hero{padding:22px}th,td{padding:9px;font-size:13px}}
</style></head><body><header><div class="shell top"><a class="brand" href="{{ url_for('home') }}">Market Street <span>Kitchen</span></a>
<nav><a href="{{ url_for('menu') }}">Menu</a>{% if current_user.is_authenticated %}<a href="{{ url_for('cart') }}">Cart</a><a href="{{ url_for('orders') }}">Orders</a><a href="{{ url_for('rewards') }}">Rewards</a>
<form method="post" action="{{ url_for('logout') }}" style="margin:0"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><button class="secondary" type="submit">Sign out</button></form>
{% else %}<a href="{{ url_for('login') }}">Sign in</a><a href="{{ url_for('register') }}">Create account</a>{% endif %}</nav></div></header>
<main class="shell">{% with messages=get_flashed_messages(with_categories=true) %}{% for category,message in messages %}<div class="notice {{ category }}">{{ message }}</div>{% endfor %}{% endwith %}{% block content %}{% endblock %}</main>
<div class="shell footer">Market Street Kitchen · Local ordering and loyalty · Training environment</div></body></html>""",
"home.html": r"""{% extends "base.html" %}{% block title %}Home{% endblock %}{% block content %}
<section class="hero"><div class="eyebrow">Neighbourhood kitchen · Pickup and delivery</div><h1>Fresh from our kitchen<br>to your table.</h1><p class="muted" style="max-width:620px">Browse the daily menu, customise your meal, place an order and collect loyalty points with every purchase.</p><a class="btn" href="{{ url_for('menu') }}">Explore the menu</a></section>
<div class="row"><div><div class="eyebrow">Our kitchen</div><h2>{{ restaurant.name }}</h2><p class="muted">{{ restaurant.description }}</p></div><span class="pill">{{ restaurant.cuisine }}</span></div>
<div class="grid">{% for item in featured %}<article class="card"><span class="pill">{{ item.category }}</span><h3 style="margin-top:12px"><a href="{{ url_for('menu_item',slug=item.slug) }}">{{ item.name }}</a></h3><p class="muted small">{{ item.description }}</p><div class="price">{{ item.price_cents|money }}</div><a class="btn secondary" href="{{ url_for('menu_item',slug=item.slug) }}">View dish</a></article>{% endfor %}</div>
{% endblock %}""",
"auth.html": r"""{% extends "base.html" %}{% block title %}{{ heading }}{% endblock %}{% block content %}
<div class="card" style="max-width:540px;margin:auto"><div class="eyebrow">Market Street Kitchen account</div><h1 style="font-size:29px">{{ heading }}</h1><form method="post" class="form"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
{% if mode=="register" %}<div class="field"><label>Name</label><input name="name" required maxlength="80"></div>{% endif %}
<div class="field"><label>Email</label><input name="email" type="email" required></div><div class="field"><label>Password</label><input name="password" type="password" required></div><button type="submit">{{ heading }}</button></form>
{% if mode=="login" %}<div class="notice" style="margin-top:18px"><strong>Training account</strong><br>Email: <code>sam@marketkitchen.test</code><br>Password: <code>kitchen2026</code></div>{% endif %}</div>{% endblock %}""",
"menu.html": r"""{% extends "base.html" %}{% block title %}Menu{% endblock %}{% block content %}
<div class="eyebrow">Market Street Kitchen</div><h1>Today's menu</h1><p class="muted">Prepared to order with seasonal ingredients. Select a dish to customise it.</p>
<div class="grid">{% for item in items %}<article class="card"><span class="pill">{{ item.category }}</span><h3 style="margin-top:12px"><a href="{{ url_for('menu_item',slug=item.slug) }}">{{ item.name }}</a></h3><p class="muted small">{{ item.description }}</p><div class="row"><span class="small muted">{% if item.max_sides %}Choose up to {{ item.max_sides }} side{% else %}Chef's selection{% endif %}</span><strong>{{ item.price_cents|money }}</strong></div><p><a class="btn secondary" href="{{ url_for('menu_item',slug=item.slug) }}">Customise</a></p></article>{% endfor %}</div>{% endblock %}""",
"item.html": r"""{% extends "base.html" %}{% block title %}{{ item.name }}{% endblock %}{% block content %}
<p class="small"><a href="{{ url_for('menu') }}">Menu</a> / {{ item.category }}</p><div class="card"><span class="pill">{{ item.category }}</span><h1>{{ item.name }}</h1><p class="muted">{{ item.description }}</p><div class="price">{{ item.price_cents|money }}</div>
{% if modifiers %}<h3>Choose your sides</h3><p class="small muted">This dish includes up to {{ item.max_sides }} side selection{% if item.max_sides != 1 %}s{% endif %}.</p>{% endif %}
<form id="item-form" method="post" action="{{ url_for('cart_add') }}" class="form" data-max-sides="{{ item.max_sides }}"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><input type="hidden" name="item_slug" value="{{ item.slug }}">
<div class="field"><label>Quantity</label><input type="number" name="quantity" value="1" min="1" step="1" required></div>
{% for modifier in modifiers %}<label style="font-weight:500"><input class="side-choice" type="checkbox" name="side_ids" value="{{ modifier.id }}" style="width:auto;margin-right:8px">{{ modifier.name }}{% if modifier.price_cents %} (+{{ modifier.price_cents|money }}){% else %} (included){% endif %}</label>{% endfor %}
<button type="submit">Add to order</button></form></div>
<script>
const form=document.getElementById("item-form");
if(form){const max=Number(form.dataset.maxSides);const choices=[...form.querySelectorAll(".side-choice")];choices.forEach(choice=>choice.addEventListener("change",()=>{const checked=choices.filter(x=>x.checked);if(checked.length>max){choice.checked=false;alert("Please choose no more than "+max+" side(s).");}}));}
</script>
{% endblock %}""",
"cart.html": r"""{% extends "base.html" %}{% block title %}Cart{% endblock %}{% block content %}
<div class="eyebrow">Your order</div><h1>Shopping cart</h1>{% if items %}<table><thead><tr><th>Dish</th><th>Quantity</th><th>Selected sides</th><th>Line total</th></tr></thead><tbody>
{% for entry in items %}<tr><td><a href="{{ url_for('menu_item',slug=entry.item.slug) }}">{{ entry.item.name }}</a></td><td><form method="post" action="{{ url_for('cart_update') }}" class="row"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><input type="hidden" name="item_id" value="{{ entry.id }}"><input type="number" name="quantity" value="{{ entry.quantity }}"><button class="secondary" type="submit">Update</button></form></td><td>{{ entry.side_names|join(", ") or "No sides" }}</td><td>{{ entry.line_total|money }}</td></tr>{% endfor %}</tbody></table>
<div class="card section"><div class="row"><div><span class="muted small">Order total</span><div class="price">{{ total|money }}</div><span class="muted small">Available loyalty points: {{ points }}</span></div>
<form method="post" action="{{ url_for('checkout') }}" class="form"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><div class="field"><label>Payment method</label><select name="payment_method"><option value="card">Test card (local settlement)</option><option value="cash_on_delivery">Cash on delivery</option></select></div>
<label style="font-weight:500"><input type="checkbox" name="redeem_points" value="1" style="width:auto;margin-right:8px">Apply available loyalty points (100 points = $1)</label><button type="submit">Place order</button></form></div></div>
{% else %}<div class="card"><p>Your cart is empty.</p><a class="btn" href="{{ url_for('menu') }}">Browse the menu</a></div>{% endif %}{% endblock %}""",
"orders.html": r"""{% extends "base.html" %}{% block title %}Orders{% endblock %}{% block content %}
<div class="eyebrow">Order history</div><h1>Your orders</h1>{% if orders %}<table><thead><tr><th>Order</th><th>Date</th><th>Order status</th><th>Payment status</th><th>Total</th></tr></thead><tbody>{% for order in orders %}<tr><td><a href="{{ url_for('order_detail',order_id=order.id) }}">#{{ order.id }}</a></td><td>{{ order.created_at.strftime('%Y-%m-%d %H:%M') }}</td><td>{{ order.status }}</td><td>{{ order.payment_status }}</td><td>{{ order.total_cents|money }}</td></tr>{% endfor %}</tbody></table>{% else %}<div class="card">No orders yet. <a href="{{ url_for('menu') }}">Browse the menu</a>.</div>{% endif %}{% endblock %}""",
"order.html": r"""{% extends "base.html" %}{% block title %}Order #{{ order.id }}{% endblock %}{% block content %}
<div class="eyebrow">Order receipt</div><h1>Order #{{ order.id }}</h1><div class="card"><div class="row"><span>Order status: <strong>{{ order.status }}</strong></span><span>Payment: <strong>{{ order.payment_status }}</strong></span><strong>{{ order.total_cents|money }}</strong></div>
{% for line in lines %}<section class="section"><h3>{{ line.item.name }}</h3><p class="muted small">Quantity: {{ line.quantity }} · Sides: {{ line.side_names|join(", ") or "No sides" }}</p>
{% if line.delivery_note %}<div class="notice">{{ line.delivery_note }}</div>{% endif %}{% if line.kitchen_note %}<div class="notice">{{ line.kitchen_note }}</div>{% endif %}</section>{% endfor %}</div><p><a href="{{ url_for('orders') }}">← Back to orders</a></p>{% endblock %}""",
"rewards.html": r"""{% extends "base.html" %}{% block title %}Rewards{% endblock %}{% block content %}
<div class="eyebrow">Market Street Rewards</div><h1>Your loyalty points</h1><div class="card"><div class="muted small">Available points</div><div class="price">{{ balance }}</div><p class="muted small">Earn 10 points for every dollar on an order. Redeem 100 points for $1 off a future order.</p><a class="btn secondary" href="{{ url_for('menu') }}">Use points on your next order</a></div>
<section class="section"><h2>Points activity</h2>{% if entries %}<table><thead><tr><th>Date</th><th>Activity</th><th>Points</th></tr></thead><tbody>{% for entry in entries %}<tr><td>{{ entry.created_at.strftime('%Y-%m-%d %H:%M:%S') }}</td><td>{{ entry.description }}</td><td>{{ entry.points }}</td></tr>{% endfor %}</tbody></table>{% else %}<div class="card muted">No points activity yet.</div>{% endif %}</section>{% endblock %}""",
}


def create_app():
    app = Flask("market_street_kitchen")
    data_dir = Path(os.environ.get("ARENA_DATA_DIR", "/var/lib/business-logic-arena"))
    data_dir.mkdir(parents=True, exist_ok=True)
    app.config.update(
        SECRET_KEY=os.environ.get("RESTAURANT_SECRET", "market-kitchen-training-session-key"),
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{data_dir / 'restaurant.sqlite3'}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SQLALCHEMY_ENGINE_OPTIONS={"connect_args": {"check_same_thread": False, "timeout": 30}},
        WTF_CSRF_TIME_LIMIT=None,
    )
    db.init_app(app)
    CSRFProtect(app)
    login_manager = LoginManager(app)
    login_manager.login_view = "login"
    app.jinja_loader = DictLoader(TEMPLATES)

    class User(UserMixin, db.Model):
        id = db.Column(db.Integer, primary_key=True)
        email = db.Column(db.String(180), unique=True, nullable=False)
        name = db.Column(db.String(80), nullable=False)
        password_hash = db.Column(db.String(255), nullable=False)
        created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
        def set_password(self, value):
            self.password_hash = generate_password_hash(value)
        def check_password(self, value):
            return check_password_hash(self.password_hash, value)

    class Restaurant(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        slug = db.Column(db.String(80), unique=True, nullable=False)
        name = db.Column(db.String(120), nullable=False)
        cuisine = db.Column(db.String(80), nullable=False)
        description = db.Column(db.String(300), nullable=False)

    class MenuItem(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        restaurant_id = db.Column(db.Integer, db.ForeignKey("restaurant.id"), nullable=False)
        slug = db.Column(db.String(100), unique=True, nullable=False)
        name = db.Column(db.String(140), nullable=False)
        category = db.Column(db.String(60), nullable=False)
        description = db.Column(db.String(300), nullable=False)
        price_cents = db.Column(db.Integer, nullable=False)
        max_sides = db.Column(db.Integer, nullable=False, default=0)

    class Modifier(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        item_id = db.Column(db.Integer, db.ForeignKey("menu_item.id"), nullable=False)
        name = db.Column(db.String(80), nullable=False)
        price_cents = db.Column(db.Integer, nullable=False, default=0)

    class CartItem(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
        item_id = db.Column(db.Integer, db.ForeignKey("menu_item.id"), nullable=False)
        quantity = db.Column(db.String(32), nullable=False)
        side_ids = db.Column(db.Text, nullable=False, default="[]")
        item = db.relationship(MenuItem)
        __table_args__ = (db.UniqueConstraint("user_id", "item_id", name="uq_restaurant_cart_item"),)

    class Order(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
        restaurant_id = db.Column(db.Integer, db.ForeignKey("restaurant.id"), nullable=False)
        total_cents = db.Column(db.Integer, nullable=False)
        status = db.Column(db.String(30), nullable=False)
        payment_method = db.Column(db.String(40), nullable=False)
        payment_status = db.Column(db.String(30), nullable=False)
        created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    class OrderItem(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
        item_id = db.Column(db.Integer, db.ForeignKey("menu_item.id"), nullable=False)
        quantity = db.Column(db.String(32), nullable=False)
        unit_price_cents = db.Column(db.Integer, nullable=False)
        side_names = db.Column(db.Text, nullable=False, default="[]")
        modifier_count = db.Column(db.Integer, nullable=False, default=0)
        delivery_note = db.Column(db.Text)
        kitchen_note = db.Column(db.Text)
        item = db.relationship(MenuItem)

    class PointsLedger(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
        order_id = db.Column(db.Integer, db.ForeignKey("order.id"))
        points = db.Column(db.Integer, nullable=False)
        description = db.Column(db.String(300), nullable=False)
        created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    app.extensions["restaurant_models"] = {
        "User": User, "Restaurant": Restaurant, "MenuItem": MenuItem, "Modifier": Modifier,
        "CartItem": CartItem, "Order": Order, "OrderItem": OrderItem, "PointsLedger": PointsLedger,
    }

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    def money(cents):
        return "$" + format(cents / 100, ",.2f")
    app.jinja_env.filters["money"] = money

    def points_balance(user_id):
        return int(db.session.query(func.coalesce(func.sum(PointsLedger.points), 0)).filter_by(user_id=user_id).scalar() or 0)

    @app.get("/healthz")
    def healthz():
        db.session.execute(text("SELECT 1"))
        return "ok", 200, {"Content-Type": "text/plain; charset=utf-8"}

    @app.get("/")
    def home():
        restaurant = Restaurant.query.filter_by(slug="market-street-kitchen").first_or_404()
        featured = MenuItem.query.order_by(MenuItem.id).limit(3).all()
        return render_template("home.html", restaurant=restaurant, featured=featured)

    @app.get("/menu")
    def menu():
        return render_template("menu.html", items=MenuItem.query.order_by(MenuItem.id).all())

    @app.get("/menu/<slug>")
    def menu_item(slug):
        item = MenuItem.query.filter_by(slug=slug).first_or_404()
        modifiers = Modifier.query.filter_by(item_id=item.id).order_by(Modifier.id).all()
        return render_template("item.html", item=item, modifiers=modifiers)

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            name = request.form.get("name", "").strip()
            password = request.form.get("password", "")
            if not email or "@" not in email or not name or len(password) < 8:
                flash("Enter a valid name, email and password of at least eight characters.", "error")
            elif User.query.filter_by(email=email).first():
                flash("An account with that email already exists.", "error")
            else:
                user = User(email=email, name=name)
                user.set_password(password)
                db.session.add(user)
                db.session.commit()
                login_user(user)
                return redirect(url_for("menu"))
        return render_template("auth.html", mode="register", heading="Create account")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            user = User.query.filter_by(email=request.form.get("email", "").strip().lower()).first()
            if user and user.check_password(request.form.get("password", "")):
                login_user(user)
                flash(f"Welcome back, {user.name}.", "success")
                return redirect(url_for("home"))
            flash("The email or password was not recognised.", "error")
        return render_template("auth.html", mode="login", heading="Sign in")

    @app.post("/logout")
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("home"))

    @app.get("/cart")
    @login_required
    def cart():
        entries = CartItem.query.filter_by(user_id=current_user.id).order_by(CartItem.id).all()
        for entry in entries:
            entry.side_names = [m.name for m in Modifier.query.filter(Modifier.id.in_(json.loads(entry.side_ids))).all()] if json.loads(entry.side_ids) else []
            entry.line_total = int((Decimal(entry.quantity) * Decimal(entry.item.price_cents)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        total = sum(entry.line_total for entry in entries)
        return render_template("cart.html", items=entries, total=total, points=points_balance(current_user.id))

    @app.post("/cart/add")
    @login_required
    def cart_add():
        item = MenuItem.query.filter_by(slug=request.form.get("item_slug", "")).first_or_404()
        quantity = request.form.get("quantity", "1")
        side_ids = request.form.getlist("side_ids")
        entry = CartItem.query.filter_by(user_id=current_user.id, item_id=item.id).first()
        if entry:
            entry.quantity = str(Decimal(entry.quantity) + Decimal(quantity))
            entry.side_ids = json.dumps(side_ids)
        else:
            db.session.add(CartItem(user_id=current_user.id, item_id=item.id, quantity=quantity,
                                    side_ids=json.dumps(side_ids)))
        db.session.commit()
        flash("The dish was added to your order.", "success")
        return redirect(url_for("cart"))

    @app.post("/cart/update")
    @login_required
    def cart_update():
        entry = CartItem.query.filter_by(id=int(request.form.get("item_id", "0")),
                                         user_id=current_user.id).first_or_404()
        entry.quantity = request.form.get("quantity", "1")
        db.session.commit()
        return redirect(url_for("cart"))

    @app.post("/cart/remove")
    @login_required
    def cart_remove():
        entry = CartItem.query.filter_by(id=int(request.form.get("item_id", "0")),
                                         user_id=current_user.id).first_or_404()
        db.session.delete(entry)
        db.session.commit()
        return redirect(url_for("cart"))

    @app.post("/checkout")
    @login_required
    def checkout():
        entries = CartItem.query.filter_by(user_id=current_user.id).all()
        if not entries:
            flash("Your cart is empty.", "error")
            return redirect(url_for("cart"))
        total = 0
        for entry in entries:
            item = db.session.get(MenuItem, entry.item_id)
            quantity = Decimal(entry.quantity)
            line = int((quantity * Decimal(item.price_cents)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
            side_ids = json.loads(entry.side_ids)
            modifiers = Modifier.query.filter(Modifier.id.in_(side_ids)).all() if side_ids else []
            line += sum(mod.price_cents for mod in modifiers)
            total += line
        if total <= 0:
            flash("Order total must be greater than zero.", "error")
            return redirect(url_for("cart"))

        balance = points_balance(current_user.id)
        points_used = 0
        discount = 0
        if request.form.get("redeem_points") == "1" and balance >= 100:
            points_used = min((balance // 100) * 100, (total // 100) * 100)
            discount = (points_used // 100) * 100
        due = total - discount
        payment_method = request.form.get("payment_method", "card")
        if payment_method not in {"card", "cash_on_delivery"}:
            payment_method = "card"
        payment_status = "paid" if payment_method == "card" else "pending"
        restaurant = Restaurant.query.filter_by(slug="market-street-kitchen").first_or_404()
        order_status = "processing" if payment_method == "cash_on_delivery" else "completed"
        order = Order(user_id=current_user.id, restaurant_id=restaurant.id, total_cents=due,
                      status=order_status, payment_method=payment_method, payment_status=payment_status)
        db.session.add(order)
        db.session.flush()
        if points_used:
            db.session.add(PointsLedger(user_id=current_user.id, order_id=order.id, points=-points_used,
                                        description=f"Redeemed {points_used} loyalty points at checkout"))
        for entry in entries:
            item = db.session.get(MenuItem, entry.item_id)
            quantity = Decimal(entry.quantity)
            side_ids = json.loads(entry.side_ids)
            modifiers = Modifier.query.filter(Modifier.id.in_(side_ids)).all() if side_ids else []
            side_names = [m.name for m in modifiers]
            unit_price = item.price_cents + sum(m.price_cents for m in modifiers)
            delivery_note = None
            kitchen_note = None
            if quantity < 1:
                delivery_note = (Path(__file__).resolve().parents[2] / "flags" / "restaurant-fractional.txt").read_text(encoding="utf-8").strip()
            if len(modifiers) > item.max_sides:
                kitchen_note = (Path(__file__).resolve().parents[2] / "flags" / "restaurant-modifiers.txt").read_text(encoding="utf-8").strip()
            db.session.add(OrderItem(order_id=order.id, item_id=item.id, quantity=str(quantity),
                                     unit_price_cents=unit_price, side_names=json.dumps(side_names),
                                     modifier_count=len(modifiers), delivery_note=delivery_note,
                                     kitchen_note=kitchen_note))
            db.session.delete(entry)
        earned = max(0, due // 10)
        if earned:
            description = f"Points earned for order #{order.id}"
            if payment_method == "cash_on_delivery" and payment_status == "pending":
                description += " — processing-order reward credit: " + (Path(__file__).resolve().parents[2] / "flags" / "restaurant-loyalty.txt").read_text(encoding="utf-8").strip()
            db.session.add(PointsLedger(user_id=current_user.id, order_id=order.id, points=earned,
                                        description=description))
        db.session.commit()
        flash(f"Order #{order.id} placed. {earned} loyalty points added.", "success")
        return redirect(url_for("order_detail", order_id=order.id))

    @app.get("/orders")
    @login_required
    def orders():
        records = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
        return render_template("orders.html", orders=records)

    @app.get("/orders/<int:order_id>")
    @login_required
    def order_detail(order_id):
        order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
        lines = OrderItem.query.filter_by(order_id=order.id).all()
        for line in lines:
            line.side_names = json.loads(line.side_names)
        return render_template("order.html", order=order, lines=lines)

    @app.get("/rewards")
    @login_required
    def rewards():
        entries = PointsLedger.query.filter_by(user_id=current_user.id).order_by(PointsLedger.created_at.desc(), PointsLedger.id.desc()).all()
        return render_template("rewards.html", entries=entries, balance=points_balance(current_user.id))

    return app


def configure_sqlite(app):
    with app.app_context():
        engine = db.engine
        @event.listens_for(engine, "connect")
        def set_sqlite_pragmas(connection, _record):
            cursor = connection.cursor()
            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.execute("PRAGMA busy_timeout=30000")
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()


def seed_restaurant_database(app):
    models = app.extensions["restaurant_models"]
    User, Restaurant, MenuItem, Modifier = (models[k] for k in ("User", "Restaurant", "MenuItem", "Modifier"))
    base = Path(__file__).resolve().parents[2]
    with app.app_context():
        db.create_all()
        if User.query.filter_by(email="sam@marketkitchen.test").first():
            return
        sam = User(email="sam@marketkitchen.test", name="Sam Rivera")
        sam.set_password("kitchen2026")
        lee = User(email="lee@marketkitchen.test", name="Lee Park")
        lee.set_password("lee-kitchen-2026")
        db.session.add_all([sam, lee])
        db.session.flush()
        restaurant = Restaurant(slug="market-street-kitchen", name="Market Street Kitchen",
                                cuisine="Modern South Asian", description="A neighbourhood kitchen serving biryani, grilled dishes and seasonal bowls.")
        db.session.add(restaurant)
        db.session.flush()
        biryani = MenuItem(restaurant_id=restaurant.id, slug="royal-biryani", name="Royal Chicken Biryani",
                           category="Rice bowls", description="Fragrant basmati rice, slow-cooked chicken, saffron and toasted spices.",
                           price_cents=9900, max_sides=0)
        platter = MenuItem(restaurant_id=restaurant.id, slug="chefs-platter", name="Chef's Sharing Platter",
                           category="Kitchen specials", description="A generous platter with a choice of one freshly prepared side.",
                           price_cents=2500, max_sides=1)
        chicken = MenuItem(restaurant_id=restaurant.id, slug="grilled-chicken-bowl", name="Grilled Chicken Bowl",
                           category="Rice bowls", description="Char-grilled chicken, turmeric rice, greens and house dressing.",
                           price_cents=3000, max_sides=1)
        veg = MenuItem(restaurant_id=restaurant.id, slug="seasonal-vegetable-bowl", name="Seasonal Vegetable Bowl",
                       category="Vegetarian", description="Seasonal vegetables, lentils, rice and herb yoghurt.",
                       price_cents=1800, max_sides=1)
        db.session.add_all([biryani, platter, chicken, veg])
        db.session.flush()
        for item, names in ((platter, ["Fries", "Cucumber Salad", "Spiced Potatoes", "Herbed Rice"]),
                            (chicken, ["Fries", "Side Salad", "Extra Rice"]),
                            (veg, ["Flatbread", "Side Salad"])):
            db.session.add_all([Modifier(item_id=item.id, name=name, price_cents=0) for name in names])
        db.session.commit()


def create_and_seed():
    app = create_app()
    configure_sqlite(app)
    seed_restaurant_database(app)
    return app
