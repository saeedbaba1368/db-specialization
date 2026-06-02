# 🗄️ Database Specialization: Each DB Saves DIFFERENT Data

> **Core idea:** Multiple databases don't mean duplicating data everywhere.  
> Each database has its own job — save only what it's best at.

---

## ❌ Wrong Pattern — Copy Everything Everywhere

```python
order = {"id": 1, "total": 100, "customer": "John"}

postgres.save(order)   # Save everything
mongo.save(order)      # Save same everything again
redis.save(order)      # Save same everything again
# WASTE of storage and effort!
```

---

## ✅ Right Pattern — Each DB Saves What It's Good At

```python
order = {
    "id": 1,
    "customer": "John",
    "items": [...],
    "total_price": 100.50,
    "shipping_address": {...},
    "delivery_updates": [...],
    "customer_review": "Great!"
}

# PostgreSQL: CRITICAL, RELATIONAL stuff
postgres.save({
    "order_id": 1,
    "customer": "John",
    "total_price": 100.50,
    "items_json": [...]       # Foreign keys, relationships
})

# MongoDB: FLEXIBLE, BIG TEXT stuff
mongo.save({
    "order_id": 1,
    "customer_review": "Great!",
    "delivery_updates": [...],   # Can add fields anytime
    "shipping_address": {...}
})

# Redis: TEMPORARY, FAST stuff
redis.save("order:1:session", {
    "last_viewed": "2024-01-01",
    "cart_items": [...]          # Expires in 1 hour
})
```

---

## 🎬 Real Example: Netflix

See [`examples/netflix_system.py`](examples/netflix_system.py)

Netflix uses many databases — each for a different job:

| Database      | Stores                                      |
|---------------|---------------------------------------------|
| Cassandra     | Watch history (massive scale, append-only)  |
| PostgreSQL    | User accounts, payments (needs ACID)        |
| Elasticsearch | Movie search (fast full-text search)        |
| Redis         | Currently-watching session (temporary/fast) |

---

## ⚠️ Why Not Copy Everything?

| Problem           | Explanation                                                  |
|-------------------|--------------------------------------------------------------|
| Storage Waste     | 10 TB × 3 databases = 30 TB 💸                              |
| Sync Nightmare    | Update in one → must update ALL others                       |
| Inconsistency     | What if PostgreSQL succeeds but MongoDB fails?               |
| Slow Performance  | Writing to 3 databases takes 3× longer                      |

---

## ✅ Exception: When You DO Copy — Replication

```python
# Master-Slave Replication (same data, different PURPOSES)
master_postgres.save(order)   # Main write database
slave_postgres.save(order)    # Read replica for reporting
slave_postgres2.save(order)   # Another copy for backups

# Cross-DB Replication (rare but valid)
postgres.save(order)
elasticsearch.save(order)     # Copy all data to enable search
```

---

## 🏆 Smart Pattern: Single Source of Truth

See [`examples/smart_order_system.py`](examples/smart_order_system.py)

```python
class SmartOrderSystem:
    def save_order(self, order):
        # PostgreSQL is the ONLY source of truth
        order_id = postgres.save(order)

        # Derive other views from the truth
        mongo.save_analytics_view(order)       # Only analytics fields
        redis.cache_recent_order(order_id)     # Only temporary cache
        elasticsearch.index_for_search(order)  # Only searchable fields
```

---

## 🍳 Kitchen Analogy

| Kitchen Item | Database      | Role                        |
|--------------|---------------|-----------------------------|
| Fridge       | PostgreSQL    | Main storage (fresh/critical)|
| Freezer      | MongoDB       | Different format, long-term  |
| Counter      | Redis         | What you're using right now  |
| Recipe Book  | Elasticsearch | Searchable reference         |

You don't put ice cream in the fridge or milk in the freezer — each has its purpose.

---

## 📊 Summary Table

| Database      | Saves                                        |
|---------------|----------------------------------------------|
| PostgreSQL    | Order total, customer name, payment status   |
| MongoDB       | Customer reviews, delivery tracking updates  |
| Redis         | Shopping cart (expires after 1 hour)         |
| Elasticsearch | Movie titles, cast, searchable text          |

**Different data. Different purposes. One happy system. 🎯**

---

## 📁 Repo Structure

```
db-specialization/
├── README.md
├── examples/
│   ├── wrong_pattern.py          # What NOT to do
│   ├── right_pattern.py          # Correct split
│   ├── netflix_system.py         # Netflix-like multi-DB design
│   ├── smart_order_system.py     # Single source of truth pattern
│   └── replication_example.py   # When copying IS valid
└── diagrams/
    └── db_roles.md               # ASCII architecture diagram
```
