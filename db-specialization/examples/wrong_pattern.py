# ❌ Wrong Pattern: Copy Everything Everywhere
# DON'T do this unless you have a very specific reason (e.g. replication)

# --- Simulated DB clients (pseudo-code style) ---

class FakeDB:
    """Simulates a database client for illustration purposes."""
    def __init__(self, name):
        self.name = name
        self.storage = {}

    def save(self, key, data):
        self.storage[key] = data
        print(f"[{self.name}] Saved: {data}")


postgres = FakeDB("PostgreSQL")
mongo    = FakeDB("MongoDB")
redis    = FakeDB("Redis")


# --- The BAD approach ---

def save_order_wrong(order: dict):
    """
    Saves the ENTIRE order to every database.
    Problems:
      - Storage waste (10 TB × 3 DBs = 30 TB)
      - Sync nightmare (update one → update all)
      - Inconsistency risk (what if mongo.save fails after postgres.save?)
      - 3× slower writes
    """
    key = f"order:{order['id']}"

    postgres.save(key, order)   # saves EVERYTHING
    mongo.save(key, order)      # saves EVERYTHING again
    redis.save(key, order)      # saves EVERYTHING again

    print("\n⚠️  Warning: You just tripled your storage with zero benefit.\n")


# --- Run demo ---
if __name__ == "__main__":
    order = {
        "id": 1,
        "customer": "John",
        "items": [{"sku": "A1", "qty": 2}, {"sku": "B3", "qty": 1}],
        "total_price": 100.50,
        "shipping_address": {"city": "Stockholm", "zip": "11122"},
        "delivery_updates": ["Shipped", "Out for delivery"],
        "customer_review": "Great product, fast shipping!",
    }

    print("=== ❌ WRONG PATTERN: Copying everything everywhere ===\n")
    save_order_wrong(order)
