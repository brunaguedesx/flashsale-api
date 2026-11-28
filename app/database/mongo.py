from pymongo import MongoClient

from app.config import settings

client = MongoClient(settings.mongodb_uri)

database = client[settings.mongodb_database]

products_collection = database["products"]
reservations_collection = database["reservations"]
reservation_events_collection = database["reservation_events"]

reservations_collection.create_index("usuario_id")
reservations_collection.create_index("product_id")
reservations_collection.create_index("status")
reservation_events_collection.create_index("product_id")