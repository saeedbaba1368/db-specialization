# 🗺️ Database Roles — Architecture Diagram

## Single Source of Truth Flow

```
                        ┌─────────────────────┐
                        │    Your Application  │
                        └──────────┬──────────┘
                                   │  write order
                                   ▼
                        ┌─────────────────────┐
                        │     PostgreSQL       │  ← SOURCE OF TRUTH
                        │  (relational, ACID)  │    Order total
                        │                      │    Customer name
                        │  order_id  PK        │    Payment status
                        │  customer  TEXT       │    Items (JSONB)
                        │  total     NUMERIC    │
                        └──────────┬──────────┘
                                   │ derive views
               ┌───────────────────┼───────────────────┐
               ▼                   ▼                   ▼
  ┌────────────────────┐ ┌──────────────────┐ ┌────────────────────┐
  │      MongoDB       │ │      Redis        │ │   Elasticsearch    │
  │  (flexible docs)   │ │  (in-memory KV)   │ │  (inverted index)  │
  │                    │ │                   │ │                    │
  │  customer_review   │ │  order:1:session  │ │  title             │
  │  delivery_updates  │ │  cart_items       │ │  cast              │
  │  shipping_address  │ │  TTL: 3600s       │ │  genre             │
  └────────────────────┘ └──────────────────┘ └────────────────────┘
  analytics / reviews     session / cache       search index
```

---

## Kitchen Analogy

```
┌──────────────────────────────────────────────────────────────┐
│                        YOUR KITCHEN                           │
│                                                               │
│   🧊 FRIDGE          🧊 FREEZER         🍽️  COUNTER           │
│   (PostgreSQL)       (MongoDB)          (Redis)               │
│                                                               │
│   Fresh food         Frozen food        What you're          │
│   Critical items     Flexible format    using RIGHT NOW      │
│   Main storage       Long-term          Temporary            │
│                                                               │
│   📖 RECIPE BOOK                                              │
│   (Elasticsearch)                                             │
│   Searchable reference                                        │
│   "Find all pasta recipes"                                    │
└──────────────────────────────────────────────────────────────┘

You don't duplicate your ice cream across fridge + freezer + counter.
Each storage has ONE job. 🎯
```

---

## Replication vs. Specialisation

```
SPECIALISATION (default pattern)
─────────────────────────────────
  PostgreSQL  ──→  relational fields only
  MongoDB     ──→  flexible fields only      ← DIFFERENT data in each
  Redis       ──→  session fields only


REPLICATION (when you DO copy)
──────────────────────────────
  master_pg   ──→  full order  (writes)
  slave_pg1   ──→  full order  (read reporting)    ← SAME data,
  slave_pg2   ──→  full order  (disaster recovery)    different ROLE
```

---

## Decision Tree

```
Do I need to store data in a new database?
│
├─ Is it the SAME data class already in another DB?
│   ├─ YES → Do I have a specific role for this copy (replication)?
│   │         ├─ YES → Replicate. Document the purpose clearly.
│   │         └─ NO  → ❌ Stop. You're creating waste.
│   │
│   └─ NO → Does this DB serve that data class better?
│           ├─ YES → ✅ Store ONLY that slice here.
│           └─ NO  → Keep it in the existing DB.
```
