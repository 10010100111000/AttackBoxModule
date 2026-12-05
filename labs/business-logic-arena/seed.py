from apps.markethub.app import create_app, seed_database

app = create_app()
seed_database(app)
print("Business Logic Arena seed data initialised.")
