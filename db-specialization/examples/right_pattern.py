# ✅ Right Pattern: Each Database Saves What It's Best At

class FakeDB:
    def __init__(self, name):
        self.name = name
        self.storage = {}

    def save(self, key, data):
        self.storage[key] = data
        fields = list(data.keys()) if isinstance(data, dict) else "value"
        print(f"  [{self.name}] key={key!r}  fields={fields}")


postgres = FakeDB("PostgreSQL")
mongo    = FakeDB("MongoDB")
redis    = FakeDB("Redis")


def save_order_right(order: dict):
    """
    Each database receives ONLY the slice of data it is optimised for.

    PostgreSQL  →  Critical, relational, ACID-safe fields
    MongoDB     →  Flexible, schema-free, large/nested fields
    Redis       →  Temporary, high-speed, short-lived cache
    """

    # ── PostgreSQL: structured, relational, payment-critical ──────────────
    postgres.save(f"order:{order['id']}", {
        "order_id":    order["id"],
        "customer":    order["customer"],
        "total_price": order["total_price"],
        "items_json":  order["items"],        # stored as JSONB column
    })

    # ── MongoDB: flexible document, big text, frequently changing fields ──
    mongo.save(f"order:{order['id']}", {
        "order_id":        order["id"],
        "customer_review": order["customer_review"],
        "delivery_updates": order["delivery_updates"],  # array grows over time
        "shipping_address": order["shipping_address"],  # nested object
    })

    # ── Redis: ephemeral session data, expires automatically ─────────────
    redis.save(f"order:{order['id']}:session", {
        "last_viewed": "2024-01-01",
        "cart_items":  order["items"],  # expires in 1 hour (TTL set on real Redis)
    })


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

    print("=== ✅ RIGHT PATTERN: Each DB saves only what it's best at ===\n")
    save_order_right(order)
    print()
    print("Result:")
    print("  PostgreSQL  → relational / payment data   ✓")
    print("  MongoDB     → flexible / review data      ✓")
    print("  Redis       → temporary / session data    ✓")
    print("  No duplicated fields between them!        🎯")
