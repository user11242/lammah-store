import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lamma.settings')
django.setup()

from games.models import Order, OrderItem
from django.db import connection

def reset_db():
    print("Beginning Order ID reset...")
    
    # 1. Delete all data via ORM (handles cascade properly usually, but explicit is good)
    # OrderItem has Cascading delete from Order, but we wipe both to be sure.
    deleted_items, _ = OrderItem.objects.all().delete()
    print(f"Deleted {deleted_items} order items.")
    
    deleted_orders, _ = Order.objects.all().delete()
    print(f"Deleted {deleted_orders} orders.")
    
    # 2. Reset SQLite Sequence
    # This table stores the next ID for auto-increment fields.
    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='games_order';")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='games_orderitem';")
        print("Reset functionality: Auto-increment sequences cleared.")

    print("SUCCESS: Next order will start at ID #1.")

if __name__ == "__main__":
    reset_db()
