import os
from app import app, db, User

ADMIN_PASSWORD = os.environ["OOUCH_ADMIN_PASSWORD"]
ALICE_PASSWORD = os.environ["OOUCH_ALICE_PASSWORD"]

with app.app_context():
    db.create_all()
    admin = User.query.filter_by(username="qtc").first()
    if admin is None:
        admin = User(username="qtc", email="qtc@oouch.trytopwn.test", is_admin=True)
        admin.set_password(ADMIN_PASSWORD)
        db.session.add(admin)
    else:
        admin.is_admin = True
        admin.set_password(ADMIN_PASSWORD)

    if User.query.filter_by(username="alice").first() is None:
        alice = User(username="alice", email="alice@oouch.trytopwn.test")
        alice.set_password(ALICE_PASSWORD)
        db.session.add(alice)

    db.session.commit()
    print("Consumer database initialized")
