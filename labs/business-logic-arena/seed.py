from apps.markethub.app import create_app as create_markethub_app, seed_database as seed_markethub
from apps.restaurant.app import create_app as create_restaurant_app, seed_restaurant_database

market = create_markethub_app()
seed_markethub(market)

restaurant = create_restaurant_app()
seed_restaurant_database(restaurant)

print("Business Logic Arena applications initialised.")
