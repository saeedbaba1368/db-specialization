# 🏆 Smart Pattern: Single Source of Truth
#
# Rule: ONE database owns the data.
# All other databases derive a VIEW from that truth.
#
# Why this matters:
#   - No inconsistency: there is only one place to update
#   - Other DBs are downstream projections, not co-owners
#   - If a secondary DB fails, you can rebuild it from the source

class FakeDB:
    def __init__(self, name):
        self.name = name
        self.storage = {}

    def save(self, key, data):
        self.storage[key] = data
        fields = list(data.keys())
        print(f"  [{self.name:>15}]  saved fields: {fields}")

    def get(self, key):
        return self.storage.get(key)


postgres      = FakeDB("PostgreSQL")       # ← SOURCE OF TRUTH
mongo         = FakeDB("MongoDB")          # ← analytics projection
redis         = FakeDB("Redis")            # ← cache projection
elasticsearch = FakeDB("Elasticsearch")   # ← search projection


class SmartOrderSystem:
    """
    PostgreSQL is the single source of truth.
    All other databases receive only the slice they need,
    derived from that one authoritative record.
    """

    def save_order(self, order: dict) -> int:
        # ── Step 1: Write to the source of truth ──────────────────────────
        order_id = order["id"]
        postgres.save(f"order:{order_id}", order)
        print(f"\n  ✅ Source of truth written (PostgreSQL, order_id={order_id})")

        # ── Step 2: Project analytics view → MongoDB ──────────────────────
        # Only fields useful for analytics dashboards
        mongo.save(f"order:{order_id}:analytics", {
            "order_id":        order_id,
            "customer_review": order.get("customer_review"),
            "delivery_updates": order.get("delivery_updates"),
            "shipping_address": order.get("shipping_address"),
        })

        # ── Step 3: Project cache → Redis ─────────────────────────────────
        # Only the identifier; app fetches full data from PostgreSQL on miss
        redis.save(f"order:{order_id}:cache", {
            "order_id":  order_id,
            "ttl":       "3600s",
        })

        # ── Step 4: Project search index → Elasticsearch ──────────────────
        # Only searchable text fields
        elasticsearch.save(f"order:{order_id}:search", {
            "order_id": order_id,
            "customer": order.get("customer"),
            "review":   order.get("customer_review"),
        })

        return order_id

    def get_order(self, order_id: int) -> dict:
        """
        Reads ALWAYS go to the source of truth (PostgreSQL).
        Redis cache would be checked first in production,
        but PostgreSQL is the fallback guarantee.
        """
        return postgres.get(f"order:{order_id}")

    def rebuild_search_index(self):
        """
        Secondary DB crashed? No problem.
        Rebuild from the source of truth.
        """
        print("\n🔄 Rebuilding Elasticsearch index from PostgreSQL...")
        for key, order in postgres.storage.items():
            if key.startswith("order:"):
                elasticsearch.save(f"{key}:search", {
                    "order_id": order.get("id"),
                    "customer": order.get("customer"),
                    "review":   order.get("customer_review"),
                })
        print("  ✅ Rebuild complete — source of truth never lost!")


# ── Run demo ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    system = SmartOrderSystem()

    order = {
        "id":               1,
        "customer":         "John",
        "items":            [{"sku": "A1", "qty": 2}],
        "total_price":      100.50,
        "shipping_address": {"city": "Stockholm", "zip": "11122"},
        "delivery_updates": ["Shipped", "Out for delivery"],
        "customer_review":  "Great product!",
    }

    print("=== 🏆 SINGLE SOURCE OF TRUTH PATTERN ===\n")
    order_id = system.save_order(order)

    print("\n\nSimulate Elasticsearch crash → rebuild from source:")
    system.rebuild_search_index()
