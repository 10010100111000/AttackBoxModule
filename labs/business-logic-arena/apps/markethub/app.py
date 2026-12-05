"""MarketHub: an original creator marketplace with persistent business workflows."""
from __future__ import annotations

import os
import time
from datetime import datetime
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
<title>{% block title %}MarketHub{% endblock %} · MarketHub</title><style>
:root{color-scheme:light;--ink:#17221e;--muted:#65736d;--line:#dce5df;--paper:#f5f8f5;--green:#176b4b;--green2:#e7f3ec}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.55 Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--green);text-decoration:none}a:hover{text-decoration:underline}.shell{max-width:1120px;margin:auto;padding:0 24px}
header{background:#fff;border-bottom:1px solid var(--line)}.top{min-height:70px;display:flex;align-items:center;justify-content:space-between;gap:20px}.brand{font-weight:800;font-size:21px;color:var(--ink)}.brand span{color:var(--green)}nav{display:flex;gap:18px;align-items:center;flex-wrap:wrap}nav a{font-size:14px;color:#34453c}
main{padding:34px 0 70px}.hero{padding:34px;border-radius:18px;background:linear-gradient(125deg,#e8f3ec,#fff);border:1px solid var(--line);margin-bottom:28px}.eyebrow{text-transform:uppercase;letter-spacing:1.4px;font-size:11px;font-weight:800;color:var(--green)}h1{font-size:34px;line-height:1.15;letter-spacing:-1px;margin:8px 0 12px}h2{font-size:22px;margin:0 0 14px}h3{font-size:17px;margin:0 0 8px}.muted{color:var(--muted)}.small{font-size:13px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px}.card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:20px}.price{font-size:21px;font-weight:800;margin:10px 0}.pill{display:inline-block;border-radius:999px;padding:4px 9px;background:var(--green2);color:var(--green);font-size:11px;font-weight:800}.btn,button{display:inline-block;border:0;border-radius:9px;padding:10px 15px;background:var(--green);color:#fff;font-weight:700;font-size:14px;cursor:pointer}.btn.secondary,button.secondary{background:#edf2ee;color:#2f453a;border:1px solid var(--line)}.row{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}.form{display:grid;gap:12px;max-width:520px}.field{display:grid;gap:5px}label{font-size:13px;font-weight:700;color:#34453c}input{width:100%;border:1px solid #cbd7cf;border-radius:8px;padding:10px 11px;background:#fff;color:var(--ink);font:inherit}input[type=number]{max-width:110px}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden}th,td{text-align:left;padding:12px 14px;border-bottom:1px solid var(--line);vertical-align:top}th{font-size:12px;text-transform:uppercase;letter-spacing:.7px;color:var(--muted);background:#f8faf8}tr:last-child td{border-bottom:0}
.notice{padding:12px 15px;border-radius:10px;background:#fff7df;border:1px solid #eedba8;margin:0 0 12px}.notice.success{background:#e9f5ed;border-color:#c7e2cf}.notice.error{background:#fff0ee;border-color:#f0c9c3}.section{margin-top:28px}.content{white-space:pre-wrap;background:#fff;border:1px solid var(--line);border-radius:12px;padding:20px}.footer{color:var(--muted);font-size:12px;padding:20px 0;border-top:1px solid var(--line)}code{background:#edf2ee;border-radius:5px;padding:2px 5px;overflow-wrap:anywhere}
@media(max-width:680px){.shell{padding:0 15px}.top{align-items:flex-start;padding:16px 0;flex-direction:column}nav{gap:10px 14px}main{padding-top:22px}h1{font-size:28px}.hero{padding:22px}th,td{padding:9px;font-size:13px}}
</style></head><body><header><div class="shell top"><a class="brand" href="{{ url_for('home') }}">Market<span>Hub</span></a>
<nav><a href="{{ url_for('articles') }}">Marketplace</a>{% if current_user.is_authenticated %}
<a href="{{ url_for('cart') }}">Cart</a><a href="{{ url_for('orders') }}">Orders</a><a href="{{ url_for('wallet') }}">Wallet</a>{% if current_user.is_merchant %}<a href="{{ url_for('billing') }}">Billing</a>{% endif %}
<form method="post" action="{{ url_for('logout') }}" style="margin:0"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><button class="secondary" type="submit">Sign out</button></form>
{% else %}<a href="{{ url_for('login') }}">Sign in</a><a href="{{ url_for('register') }}">Create account</a>{% endif %}</nav></div></header>
<main class="shell">{% with messages=get_flashed_messages(with_categories=true) %}{% for category,message in messages %}<div class="notice {{ category }}">{{ message }}</div>{% endfor %}{% endwith %}{% block content %}{% endblock %}</main>
<div class="shell footer">MarketHub · Independent creator marketplace · Training environment</div></body></html>""",
"home.html": r"""{% extends "base.html" %}{% block title %}Home{% endblock %}{% block content %}
<section class="hero"><div class="eyebrow">Independent creator marketplace</div><h1>Good work deserves<br>good business.</h1><p class="muted" style="max-width:620px">Discover editorial research, creator resources and studio collections. MarketHub brings purchasing, seller billing and store credit together in one workspace.</p><a class="btn" href="{{ url_for('articles') }}">Explore the marketplace</a></section>
<div class="row"><div><div class="eyebrow">Selected for you</div><h2>Featured publications</h2></div><a href="{{ url_for('articles') }}">View all articles →</a></div>
<div class="grid">{% for article in featured %}<article class="card"><span class="pill">{{ article.category }}</span><h3 style="margin-top:12px"><a href="{{ url_for('article',slug=article.slug) }}">{{ article.title }}</a></h3><p class="muted small">{{ article.excerpt }}</p><div class="price">{{ article.price_cents|money }}</div><a class="btn secondary" href="{{ url_for('article',slug=article.slug) }}">View publication</a></article>{% endfor %}</div>
<section class="section card"><div class="eyebrow">One workspace</div><h2>Purchases, billing and account credit</h2><p class="muted">Buy publications, review your orders, manage marketplace credit and keep track of seller settlements from the same account.</p></section>{% endblock %}""",
"auth.html": r"""{% extends "base.html" %}{% block title %}{{ heading }}{% endblock %}{% block content %}
<div class="card" style="max-width:540px;margin:auto"><div class="eyebrow">MarketHub account</div><h1 style="font-size:29px">{{ heading }}</h1><form method="post" class="form"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
{% if mode=="register" %}<div class="field"><label>Name</label><input name="name" required maxlength="80"></div>{% endif %}
<div class="field"><label>Email</label><input name="email" type="email" required autocomplete="username"></div><div class="field"><label>Password</label><input name="password" type="password" required autocomplete="current-password"></div><button type="submit">{{ heading }}</button></form>
{% if mode=="login" %}<div class="notice" style="margin-top:18px"><strong>Training workspace account</strong><br>Email: <code>mira@markethub.test</code><br>Password: <code>market2026</code></div><p class="small muted">New here? <a href="{{ url_for('register') }}">Create a buyer account</a>.</p>{% else %}<p class="small muted">Already registered? <a href="{{ url_for('login') }}">Sign in</a>.</p>{% endif %}</div>{% endblock %}""",
"articles.html": r"""{% extends "base.html" %}{% block title %}Marketplace{% endblock %}{% block content %}
<div class="eyebrow">Browse publications</div><h1>Marketplace</h1><p class="muted">Research, editorial services and collections from independent creators.</p>
<div class="grid">{% for article in articles %}<article class="card"><span class="pill">{{ article.category }}</span><h3 style="margin-top:12px"><a href="{{ url_for('article',slug=article.slug) }}">{{ article.title }}</a></h3><p class="muted small">{{ article.excerpt }}</p><div class="row"><span class="small muted">{{ article.word_count }} words</span><strong>{{ article.price_cents|money }}</strong></div><p><a class="btn secondary" href="{{ url_for('article',slug=article.slug) }}">View details</a></p></article>{% endfor %}</div>{% endblock %}""",
"article.html": r"""{% extends "base.html" %}{% block title %}{{ article.title }}{% endblock %}{% block content %}
<p class="small"><a href="{{ url_for('articles') }}">Marketplace</a> / {{ article.category }}</p><div class="card"><span class="pill">{{ article.category }}</span><h1>{{ article.title }}</h1><p class="muted">{{ article.excerpt }}</p><div class="row"><span class="muted small">{{ article.word_count }} words</span><strong class="price">{{ article.price_cents|money }}</strong></div>
{% if entitled or article.price_cents==0 %}<div class="content">{{ article.body }}</div>{% else %}<div class="notice">The full publication is available to customers who have completed an order.</div>{% if current_user.is_authenticated %}<form method="post" action="{{ url_for('cart_add') }}" class="row"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><input type="hidden" name="article_slug" value="{{ article.slug }}"><label>Quantity <input type="number" name="quantity" value="1" min="1" max="20"></label><button type="submit">Add to cart</button></form>{% else %}<a class="btn" href="{{ url_for('login') }}">Sign in to purchase</a>{% endif %}{% endif %}</div>{% endblock %}""",
"cart.html": r"""{% extends "base.html" %}{% block title %}Cart{% endblock %}{% block content %}
<div class="eyebrow">Your selections</div><h1>Shopping cart</h1>{% if items %}<table><thead><tr><th>Publication</th><th>Unit price</th><th>Quantity</th><th>Line total</th></tr></thead><tbody>
{% for item in items %}<tr><td><a href="{{ url_for('article',slug=item.article.slug) }}">{{ item.article.title }}</a></td><td>{{ item.article.price_cents|money }}</td><td><form method="post" action="{{ url_for('cart_update') }}" class="row"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><input type="hidden" name="article_slug" value="{{ item.article.slug }}"><input type="number" name="quantity" value="{{ item.quantity }}"><button class="secondary" type="submit">Update</button></form></td><td>{{ (item.quantity*item.article.price_cents)|money }}</td></tr>{% endfor %}</tbody></table>
<div class="card section"><div class="row"><div><span class="muted small">Order total</span><div class="price">{{ total|money }}</div><span class="muted small">Available wallet balance: {{ balance|money }}</span></div><form method="post" action="{{ url_for('checkout') }}"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><button type="submit">Place order</button></form></div></div>
{% else %}<div class="card"><p>Your cart is empty.</p><a class="btn" href="{{ url_for('articles') }}">Browse the marketplace</a></div>{% endif %}{% endblock %}""",
"orders.html": r"""{% extends "base.html" %}{% block title %}Orders{% endblock %}{% block content %}
<div class="eyebrow">Purchase history</div><h1>Your orders</h1>{% if orders %}<table><thead><tr><th>Order</th><th>Date</th><th>Status</th><th>Total</th></tr></thead><tbody>{% for order in orders %}<tr><td><a href="{{ url_for('order_detail',order_id=order.id) }}">#{{ order.id }}</a></td><td>{{ order.created_at.strftime('%Y-%m-%d %H:%M') }}</td><td>{{ order.status }}</td><td>{{ order.total_cents|money }}</td></tr>{% endfor %}</tbody></table>{% else %}<div class="card">No orders yet. <a href="{{ url_for('articles') }}">Browse the marketplace</a>.</div>{% endif %}{% endblock %}""",
"order.html": r"""{% extends "base.html" %}{% block title %}Order #{{ order.id }}{% endblock %}{% block content %}
<div class="eyebrow">Purchase receipt</div><h1>Order #{{ order.id }}</h1><div class="card"><div class="row"><span class="muted">Status: {{ order.status }}</span><strong>{{ order.total_cents|money }}</strong></div><table style="margin-top:18px"><thead><tr><th>Publication</th><th>Quantity</th><th>Unit price</th></tr></thead><tbody>{% for item in items %}<tr><td>{{ item.article.title }}</td><td>{{ item.quantity }}</td><td>{{ item.unit_price_cents|money }}</td></tr>{% endfor %}</tbody></table></div><p><a href="{{ url_for('orders') }}">← Back to orders</a></p>{% endblock %}""",
"billing.html": r"""{% extends "base.html" %}{% block title %}Seller billing{% endblock %}{% block content %}
<div class="eyebrow">Merchant workspace</div><h1>Billing and fee credits</h1><p class="muted">Review platform fees, support offers and account adjustments.</p>
<div class="grid"><div class="card"><div class="muted small">Available fee credits</div><div class="price">{{ credit_total|money }}</div><span class="pill">Merchant account</span></div><div class="card"><div class="muted small">Offer status</div><div class="price" style="font-size:19px">{{ "Accepted" if offer.accepted else "Awaiting acceptance" }}</div><span class="muted small">Support reference {{ offer.reference }}</span></div></div>
<section class="section card"><h2>Support fee discount</h2><p>{{ offer.description }}</p><div class="price">{{ offer.amount_cents|money }}</div>{% if not offer.accepted %}<form method="post" action="{{ url_for('accept_fee_offer',offer_id=offer.id) }}"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><button type="submit">Accept fee discount</button></form>{% else %}<p class="notice success">This offer has been accepted. Your fee-credit ledger is up to date.</p>{% endif %}</section>
<section class="section"><h2>Fee-credit activity</h2>{% if credits %}<table><thead><tr><th>Date</th><th>Reference</th><th>Amount</th></tr></thead><tbody>{% for credit in credits %}<tr><td>{{ credit.created_at.strftime('%Y-%m-%d %H:%M') }}</td><td>{{ credit.reference }}</td><td>{{ credit.amount_cents|money }}</td></tr>{% endfor %}</tbody></table>{% else %}<div class="card muted">No fee credits have been applied.</div>{% endif %}</section>
{% if memo_visible %}<section class="section card"><div class="eyebrow">Account reconciliation</div><h2>{{ memo.title }}</h2><p class="content">{{ memo.body }}</p></section>{% endif %}{% endblock %}""",
"wallet.html": r"""{% extends "base.html" %}{% block title %}Wallet{% endblock %}{% block content %}
<div class="eyebrow">Account balance</div><h1>Wallet</h1><div class="card"><div class="muted small">Available store credit</div><div class="price">{{ balance|money }}</div><a class="btn secondary" href="{{ url_for('redeem_gift_card') }}">Redeem a gift card</a></div>
<section class="section"><h2>Gift cards received</h2>{% if cards %}<div class="grid">{% for card in cards %}<div class="card"><span class="pill">{{ "Redeemed" if card.redeemed_at else "Ready to redeem" }}</span><h3 style="margin-top:10px">A gift from the MarketHub team</h3><div class="price">{{ card.amount_cents|money }}</div><p class="small muted">Gift card code: <code>{{ card.code }}</code></p><a href="{{ url_for('redeem_gift_card') }}">Open redemption page</a></div>{% endfor %}</div>{% else %}<div class="card muted">No gift cards have been received.</div>{% endif %}</section>
<section class="section"><h2>Wallet activity</h2>{% if transactions %}<table><thead><tr><th>Date</th><th>Description</th><th>Amount</th></tr></thead><tbody>{% for tx in transactions %}<tr><td>{{ tx.created_at.strftime('%Y-%m-%d %H:%M:%S') }}</td><td>{{ tx.description }}</td><td>{{ tx.amount_cents|money }}</td></tr>{% endfor %}</tbody></table>{% else %}<div class="card muted">No wallet activity yet.</div>{% endif %}</section>{% endblock %}""",
"redeem.html": r"""{% extends "base.html" %}{% block title %}Redeem gift card{% endblock %}{% block content %}
<div class="eyebrow">Wallet services</div><h1>Redeem a gift card</h1><div class="card" style="max-width:560px"><p class="muted">Enter the code from a gift card you received. Successful redemption adds the card value to your MarketHub wallet.</p>
{% if result %}<div class="notice {{ 'success' if success else 'error' }}">{{ result }}</div>{% endif %}
<form method="post" class="form"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><div class="field"><label>Gift card code</label><input name="code" value="{{ code or '' }}" required autocomplete="off"></div><button type="submit">Redeem now</button></form></div>{% endblock %}""",
}
def create_app():
    app = Flask("markethub")
    data_dir = Path(os.environ.get("ARENA_DATA_DIR", "/var/lib/business-logic-arena"))
    data_dir.mkdir(parents=True, exist_ok=True)
    app.config.update(
        SECRET_KEY=os.environ.get("MARKETHUB_SECRET", "markethub-training-session-key-change-me"),
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{data_dir / 'markethub.sqlite3'}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SQLALCHEMY_ENGINE_OPTIONS={"connect_args": {"check_same_thread": False, "timeout": 30}},
        WTF_CSRF_TIME_LIMIT=None,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    db.init_app(app)
    csrf = CSRFProtect(app)
    login_manager = LoginManager(app)
    login_manager.login_view = "login"
    login_manager.login_message = "Please sign in to continue."
    app.jinja_loader = DictLoader(TEMPLATES)

    class User(UserMixin, db.Model):
        id = db.Column(db.Integer, primary_key=True)
        email = db.Column(db.String(180), unique=True, nullable=False)
        name = db.Column(db.String(80), nullable=False)
        password_hash = db.Column(db.String(255), nullable=False)
        is_merchant = db.Column(db.Boolean, nullable=False, default=False)
        created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
        def set_password(self, password):
            self.password_hash = generate_password_hash(password)
        def check_password(self, password):
            return check_password_hash(self.password_hash, password)

    class Article(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        slug = db.Column(db.String(100), unique=True, nullable=False)
        title = db.Column(db.String(180), nullable=False)
        category = db.Column(db.String(60), nullable=False)
        word_count = db.Column(db.Integer, nullable=False)
        price_cents = db.Column(db.Integer, nullable=False)
        excerpt = db.Column(db.String(300), nullable=False)
        body = db.Column(db.Text, nullable=False)
        featured = db.Column(db.Boolean, nullable=False, default=False)

    class CartItem(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
        article_id = db.Column(db.Integer, db.ForeignKey("article.id"), nullable=False)
        quantity = db.Column(db.Integer, nullable=False)
        article = db.relationship(Article)
        __table_args__ = (db.UniqueConstraint("user_id", "article_id", name="uq_cart_user_article"),)

    class Order(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
        total_cents = db.Column(db.Integer, nullable=False)
        status = db.Column(db.String(30), nullable=False, default="paid")
        created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    class OrderItem(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
        article_id = db.Column(db.Integer, db.ForeignKey("article.id"), nullable=False)
        quantity = db.Column(db.Integer, nullable=False)
        unit_price_cents = db.Column(db.Integer, nullable=False)
        article = db.relationship(Article)

    class Entitlement(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
        article_id = db.Column(db.Integer, db.ForeignKey("article.id"), nullable=False)
        order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
        created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
        __table_args__ = (db.UniqueConstraint("user_id", "article_id", name="uq_entitlement_user_article"),)

    class FeeOffer(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
        reference = db.Column(db.String(50), unique=True, nullable=False)
        amount_cents = db.Column(db.Integer, nullable=False)
        description = db.Column(db.String(300), nullable=False)
        accepted = db.Column(db.Boolean, nullable=False, default=False)
        accepted_at = db.Column(db.DateTime)

    class FeeCredit(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
        offer_id = db.Column(db.Integer, db.ForeignKey("fee_offer.id"), nullable=False)
        reference = db.Column(db.String(60), nullable=False)
        amount_cents = db.Column(db.Integer, nullable=False)
        created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    class BillingMemo(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
        title = db.Column(db.String(180), nullable=False)
        body = db.Column(db.Text, nullable=False)

    class GiftCard(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
        code = db.Column(db.String(80), unique=True, nullable=False)
        amount_cents = db.Column(db.Integer, nullable=False)
        redeemed_at = db.Column(db.DateTime)

    class WalletTransaction(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
        gift_card_id = db.Column(db.Integer, db.ForeignKey("gift_card.id"))
        amount_cents = db.Column(db.Integer, nullable=False)
        description = db.Column(db.String(180), nullable=False)
        created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    app.extensions["markethub_models"] = {
        "User": User, "Article": Article, "CartItem": CartItem, "Order": Order,
        "OrderItem": OrderItem, "Entitlement": Entitlement, "FeeOffer": FeeOffer,
        "FeeCredit": FeeCredit, "BillingMemo": BillingMemo, "GiftCard": GiftCard,
        "WalletTransaction": WalletTransaction,
    }

    app.extensions["markethub_models"] = {
        "User": User, "Article": Article, "CartItem": CartItem, "Order": Order,
        "OrderItem": OrderItem, "Entitlement": Entitlement, "FeeOffer": FeeOffer,
        "FeeCredit": FeeCredit, "BillingMemo": BillingMemo, "GiftCard": GiftCard,
        "WalletTransaction": WalletTransaction,
    }

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    def money(cents):
        return "$" + format(cents / 100, ",.2f")
    app.jinja_env.filters["money"] = money

    def wallet_balance(user_id):
        return int(db.session.query(func.coalesce(func.sum(WalletTransaction.amount_cents), 0)).filter_by(user_id=user_id).scalar() or 0)

    def merchant_required(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if not current_user.is_merchant:
                abort(403)
            return view(*args, **kwargs)
        return wrapped

    @app.get("/healthz")
    def healthz():
        db.session.execute(text("SELECT 1"))
        return "ok", 200, {"Content-Type": "text/plain; charset=utf-8"}

    @app.get("/")
    def home():
        featured = Article.query.filter_by(featured=True).order_by(Article.id).all()
        return render_template("home.html", featured=featured)

    @app.get("/articles")
    def articles():
        return render_template("articles.html", articles=Article.query.order_by(Article.id).all())

    @app.get("/articles/<slug>")
    def article(slug):
        item = Article.query.filter_by(slug=slug).first_or_404()
        entitled = current_user.is_authenticated and Entitlement.query.filter_by(user_id=current_user.id, article_id=item.id).first() is not None
        return render_template("article.html", article=item, entitled=entitled)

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
                user = User(email=email, name=name, is_merchant=False)
                user.set_password(password)
                db.session.add(user)
                db.session.commit()
                login_user(user)
                flash("Your buyer account is ready.", "success")
                return redirect(url_for("articles"))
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
        flash("You have signed out.", "success")
        return redirect(url_for("home"))

    @app.get("/cart")
    @login_required
    def cart():
        items = CartItem.query.filter_by(user_id=current_user.id).order_by(CartItem.id).all()
        total = sum(item.quantity * item.article.price_cents for item in items)
        return render_template("cart.html", items=items, total=total, balance=wallet_balance(current_user.id))

    @app.post("/cart/add")
    @login_required
    def cart_add():
        item = Article.query.filter_by(slug=request.form.get("article_slug", "")).first_or_404()
        quantity = int(request.form.get("quantity", "1"))
        cart_item = CartItem.query.filter_by(user_id=current_user.id, article_id=item.id).first()
        if cart_item:
            cart_item.quantity += quantity
        else:
            db.session.add(CartItem(user_id=current_user.id, article_id=item.id, quantity=quantity))
        db.session.commit()
        flash("The publication was added to your cart.", "success")
        return redirect(url_for("cart"))

    @app.post("/cart/update")
    @login_required
    def cart_update():
        article_item = Article.query.filter_by(slug=request.form.get("article_slug", "")).first_or_404()
        item = CartItem.query.filter_by(user_id=current_user.id, article_id=article_item.id).first_or_404()
        item.quantity = int(request.form.get("quantity", "1"))
        db.session.commit()
        flash("Cart quantity updated.", "success")
        return redirect(url_for("cart"))

    @app.post("/cart/remove")
    @login_required
    def cart_remove():
        article_item = Article.query.filter_by(slug=request.form.get("article_slug", "")).first_or_404()
        item = CartItem.query.filter_by(user_id=current_user.id, article_id=article_item.id).first_or_404()
        db.session.delete(item)
        db.session.commit()
        return redirect(url_for("cart"))

    @app.post("/checkout")
    @login_required
    def checkout():
        items = CartItem.query.filter_by(user_id=current_user.id).all()
        if not items:
            flash("Your cart is empty.", "error")
            return redirect(url_for("cart"))
        total = sum(item.quantity * item.article.price_cents for item in items)
        if total <= 0:
            flash("The order total must be greater than zero.", "error")
            return redirect(url_for("cart"))
        balance = wallet_balance(current_user.id)
        if total > balance:
            flash(f"Insufficient wallet credit. Your balance is {money(balance)}.", "error")
            return redirect(url_for("cart"))
        order = Order(user_id=current_user.id, total_cents=total, status="paid")
        db.session.add(order)
        db.session.flush()
        for item in items:
            db.session.add(OrderItem(order_id=order.id, article_id=item.article_id,
                                     quantity=item.quantity, unit_price_cents=item.article.price_cents))
            if item.quantity > 0 and Entitlement.query.filter_by(user_id=current_user.id, article_id=item.article_id).first() is None:
                db.session.add(Entitlement(user_id=current_user.id, article_id=item.article_id, order_id=order.id))
            db.session.delete(item)
        db.session.add(WalletTransaction(user_id=current_user.id, amount_cents=-total,
                                         description=f"Marketplace order #{order.id}"))
        db.session.commit()
        flash(f"Order #{order.id} has been placed.", "success")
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
        return render_template("order.html", order=order, items=OrderItem.query.filter_by(order_id=order.id).all())

    @app.get("/billing")
    @merchant_required
    def billing():
        offer = FeeOffer.query.filter_by(user_id=current_user.id).first_or_404()
        credits = FeeCredit.query.filter_by(user_id=current_user.id).order_by(FeeCredit.created_at.desc()).all()
        credit_total = sum(item.amount_cents for item in credits)
        memo = BillingMemo.query.filter_by(user_id=current_user.id).first()
        return render_template("billing.html", offer=offer, credits=credits, credit_total=credit_total,
                               memo=memo, memo_visible=memo is not None and credit_total > offer.amount_cents)

    @app.post("/billing/offers/<int:offer_id>/accept")
    @merchant_required
    def accept_fee_offer(offer_id):
        offer = FeeOffer.query.filter_by(id=offer_id, user_id=current_user.id).first_or_404()
        # Reproduction of H1 #1849626: accepted state is written but never enforced on replay.
        credit_count = FeeCredit.query.filter_by(user_id=current_user.id, offer_id=offer.id).count()
        db.session.add(FeeCredit(user_id=current_user.id, offer_id=offer.id,
                                 reference=f"{offer.reference}-{credit_count + 1:02d}",
                                 amount_cents=offer.amount_cents))
        offer.accepted = True
        offer.accepted_at = datetime.utcnow()
        db.session.commit()
        flash("The fee discount was added to your account.", "success")
        return redirect(url_for("billing"))

    @app.get("/wallet")
    @login_required
    def wallet():
        cards = GiftCard.query.filter_by(user_id=current_user.id).order_by(GiftCard.id).all()
        transactions = WalletTransaction.query.filter_by(user_id=current_user.id).order_by(
            WalletTransaction.created_at.desc(), WalletTransaction.id.desc()).all()
        return render_template("wallet.html", cards=cards, transactions=transactions,
                               balance=wallet_balance(current_user.id))

    @app.route("/wallet/redeem", methods=["GET", "POST"])
    @login_required
    def redeem_gift_card():
        if request.method == "GET":
            return render_template("redeem.html", result=None, success=False, code="")
        code = request.form.get("code", "").strip()
        user_id = current_user.id
        card = GiftCard.query.filter_by(code=code, user_id=user_id).first()
        if card is None:
            return render_template("redeem.html", result="This gift card could not be found for your account.", success=False, code=code)
        if card.redeemed_at is not None:
            return render_template("redeem.html", result="This gift card has already been redeemed.", success=False, code=code)
        # Reproduction of H1 #759247: the unused check is separate from the credit and consumed-state write.
        card_id, amount_cents = card.id, card.amount_cents
        db.session.remove()
        time.sleep(0.35)
        card = db.session.get(GiftCard, card_id)
        if card is None:
            abort(404)
        db.session.add(WalletTransaction(user_id=user_id, gift_card_id=card_id, amount_cents=amount_cents,
                                         description=f"Gift card redemption {code}"))
        card.redeemed_at = datetime.utcnow()
        db.session.commit()
        return render_template("redeem.html", result=f"Gift card redeemed. {money(amount_cents)} was added to your wallet.",
                               success=True, code=code)

    configure_sqlite(app)
    return app


def seed_database(app):
    models = app.extensions["markethub_models"]
    User = models["User"]
    Article = models["Article"]
    WalletTransaction = models["WalletTransaction"]
    FeeOffer = models["FeeOffer"]
    BillingMemo = models["BillingMemo"]
    GiftCard = models["GiftCard"]
    base = Path(__file__).resolve().parents[2]
    flag_dir = base / "flags"
    flags = {
        "article": (flag_dir / "article.txt").read_text(encoding="utf-8").strip(),
        "billing": (flag_dir / "billing.txt").read_text(encoding="utf-8").strip(),
        "gift_card": (flag_dir / "gift-card.txt").read_text(encoding="utf-8").strip(),
    }
    with app.app_context():
        db.create_all()
        if User.query.filter_by(email="mira@markethub.test").first():
            return
        merchant = User(email="mira@markethub.test", name="Mira Chen", is_merchant=True)
        merchant.set_password("market2026")
        buyer = User(email="noah@market.test", name="Noah Reed", is_merchant=False)
        buyer.set_password("noah-market-2026")
        db.session.add_all([merchant, buyer])
        db.session.flush()
        db.session.add_all([
            Article(slug="market-intelligence-brief", title="Market Intelligence Brief",
                    category="Editorial Research", word_count=500, price_cents=4000,
                    excerpt="A concise research brief for independent publishers.",
                    body="Market Intelligence Brief\n\nThis full publication is available to customers who complete an order.\n\nResearch note: " + flags["article"], featured=True),
            Article(slug="creator-strategy-review", title="Creator Strategy Review",
                    category="Editorial Research", word_count=1000, price_cents=7000,
                    excerpt="A practical review of creator-market positioning and growth.",
                    body="A detailed review of audience research, publishing cadence and creator-market positioning.", featured=True),
            Article(slug="studio-vault-collection", title="Studio Vault Collection",
                    category="Studio Collections", word_count=2400, price_cents=15000,
                    excerpt="A premium collection of production notes and archival research.",
                    body="Studio Vault Collection\n\nThis premium collection is delivered to customers after purchase.\n\nArchive reference: " + flags["gift_card"], featured=True),
            Article(slug="independent-publisher-starter", title="Independent Publisher Starter Guide",
                    category="Guides", word_count=700, price_cents=0,
                    excerpt="A free introduction to publishing on a small team.",
                    body="Start with a clear editorial calendar, a sustainable production process and a reliable archive."),
            Article(slug="seller-growth-report", title="Seller Growth Report",
                    category="Seller Resources", word_count=1500, price_cents=9500,
                    excerpt="A report on customer retention, catalogue quality and repeat purchases.",
                    body="Seller growth depends on fulfilment quality, useful catalogue data and clear customer communication.")
        ])
        db.session.add(WalletTransaction(user_id=merchant.id, amount_cents=2000, description="Welcome wallet credit"))
        db.session.add(FeeOffer(user_id=merchant.id, reference="SUPPORT-FEE-2026-041", amount_cents=2000000,
                                description="A one-time $20,000 processing-fee discount approved by Merchant Support."))
        db.session.add(BillingMemo(user_id=merchant.id, title="Quarterly fee-credit reconciliation",
                                   body="The account reconciliation team recorded the following internal note for this merchant: " + flags["billing"]))
        db.session.add(GiftCard(user_id=merchant.id, code="MARKET-GIFT-25-2026", amount_cents=2500))
        db.session.commit()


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
