# 🔁 Exception: Replication — When Copying IS Valid
#
# This is the one legitimate case where you DO copy all data.
# But the PURPOSE is different for each copy — not duplication for duplication's sake.
#
# Two flavours:
#   1. Master-Slave Replication     → same DB type, same data, different ROLE
#   2. Cross-Database Replication   → different DB types, different ACCESS PATTERN

class FakeDB:
    def __init__(self, name, role):
        self.name = name
        self.role = role
        self.storage = {}

    def save(self, key, data):
        self.storage[key] = data
        print(f"  [{self.name:>18}] ({self.role})  ← {key}")


# ── 1. Master-Slave Replication ───────────────────────────────────────────

master_postgres  = FakeDB("PostgreSQL master", "writes")
slave_postgres   = FakeDB("PostgreSQL slave 1", "read replica / reporting")
slave_postgres2  = FakeDB("PostgreSQL slave 2", "backup / disaster recovery")


def save_with_replication(order: dict):
    """
    All three hold IDENTICAL data — but serve different purposes:
      master  → handles all writes
      slave1  → serves read-heavy reporting queries (doesn't slow down master)
      slave2  → geographic backup / disaster recovery
    """
    key = f"order:{order['id']}"
    master_postgres.save(key, order)
    slave_postgres.save(key, order)
    slave_postgres2.save(key, order)


# ── 2. Cross-Database Replication ────────────────────────────────────────

postgres_main    = FakeDB("PostgreSQL",    "source of truth")
elasticsearch_cp = FakeDB("Elasticsearch", "full copy for search capability")


def replicate_to_elasticsearch(order: dict):
    """
    Rare but valid: copy ALL fields into Elasticsearch so users can
    search across every attribute (order ID, customer name, address…).

    The key insight: Elasticsearch here is NOT a primary store —
    it is a search INDEX that happens to hold all fields.
    PostgreSQL is still the source of truth.
    """
    key = f"order:{order['id']}"
    postgres_main.save(key, order)
    elasticsearch_cp.save(key, order)  # full copy intentional here


# ── Run demo ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    order = {
        "id":          1,
        "customer":    "John",
        "total_price": 100.50,
        "status":      "shipped",
    }

    print("=== 🔁 REPLICATION: When copying IS valid ===\n")

    print("── Pattern 1: Master-Slave (same DB type) ──")
    save_with_replication(order)
    print()
    print("  Why valid? Each slave has a DIFFERENT PURPOSE:")
    print("    slave1 → offload read traffic from master")
    print("    slave2 → geographic backup")
    print()

    print("── Pattern 2: Cross-DB (different DB types) ──")
    replicate_to_elasticsearch(order)
    print()
    print("  Why valid? Elasticsearch enables full-text search")
    print("  that PostgreSQL can't do efficiently.")
    print("  PostgreSQL remains the source of truth.")

    print()
    print("Key rule: copying is valid when each copy serves a DISTINCT purpose.")
    print("Copying without a clear reason = waste.  ❌")
