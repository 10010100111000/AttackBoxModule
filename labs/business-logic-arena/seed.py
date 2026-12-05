from apps.markethub.app import create_app, seed_database, configure_sqlite

app = create_app()
configure_sqlite(app)
seed_database(app)
print("Business Logic Arena seed data initialised.")
