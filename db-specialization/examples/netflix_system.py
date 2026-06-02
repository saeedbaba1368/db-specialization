# 🎬 Real-World Example: Netflix-Style Multi-Database System
#
# Netflix is famous for using many specialised databases.
# Each one handles a different class of data/access pattern.
#
# This file shows the pattern in runnable Python pseudo-code.

from datetime import datetime


# ── Simulated DB clients ──────────────────────────────────────────────────

class FakeDB:
    def __init__(self, name, strength):
        self.name = name
        self.strength = strength
        self.storage = {}

    def save(self, operation, data):
        key = f"{operation}:{list(data.values())[0]}"
        self.storage[key] = data
        print(f"  [{self.name:>15}]  {operation:<30}  ← {self.strength}")


cassandra     = FakeDB("Cassandra",     "massive scale / append-only writes")
postgres      = FakeDB("PostgreSQL",    "ACID transactions / billing")
elasticsearch = FakeDB("Elasticsearch", "fast full-text search")
redis         = FakeDB("Redis",         "sub-millisecond / ephemeral")


# ── Netflix-like system ───────────────────────────────────────────────────

class NetflixSystem:
    """
    Illustrates how Netflix-style architecture assigns each database
    a specific, non-overlapping responsibility.
    """

    def record_watch_event(self, user_id: int, movie: dict, timestamp: str):
        """User pressed Play — four databases, four different jobs."""
        print(f"\n▶  User {user_id} started watching '{movie['title']}'\n")

        # Cassandra: append-only watch history at massive scale
        # Billions of events/day; Cassandra handles this with ease.
        cassandra.save("watch_history", {
            "user_id":   user_id,
            "movie_id":  movie["id"],
            "timestamp": timestamp,
        })

        # PostgreSQL: billing / subscription is ACID-critical
        # If this fails we must NOT charge the user incorrectly.
        postgres.save("user_payment_check", {
            "user_id":      user_id,
            "subscription": "premium",
            "valid_until":  "2025-12-31",
        })

        # Elasticsearch: keep search index fresh
        # Title, cast, genre — needs full-text search, not relational joins.
        elasticsearch.save("index_movie", {
            "movie_id": movie["id"],
            "title":    movie["title"],
            "cast":     movie["cast"],
            "genre":    movie["genre"],
        })

        # Redis: current viewing session — temporary, must be instant
        # Progress bar, resume point — expires when session ends.
        redis.save("current_session", {
            "user_id":   user_id,
            "movie_id":  movie["id"],
            "progress":  "00:04:32",   # resume timestamp
            "ttl":       "3600s",      # expires in 1 hour
        })

    def search_movies(self, query: str):
        """
        Search goes ONLY to Elasticsearch.
        PostgreSQL would be slow here; Cassandra can't do it at all.
        """
        print(f"\n🔍  Searching for: '{query}'")
        print(f"  [Elasticsearch]  full-text search on title/cast/genre  ← perfect tool")

    def process_payment(self, user_id: int, amount: float):
        """
        Payment goes ONLY to PostgreSQL.
        Need ACID — partial writes must never happen.
        """
        print(f"\n💳  Processing payment of ${amount} for user {user_id}")
        postgres.save("payment_transaction", {
            "user_id": user_id,
            "amount":  amount,
            "status":  "charged",
        })


# ── Run demo ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    system = NetflixSystem()

    movie = {
        "id":    42,
        "title": "Inception",
        "cast":  ["Leonardo DiCaprio", "Joseph Gordon-Levitt"],
        "genre": "sci-fi / thriller",
    }

    system.record_watch_event(
        user_id=1001,
        movie=movie,
        timestamp=datetime.utcnow().isoformat(),
    )

    system.search_movies("sci-fi thriller heist")
    system.process_payment(user_id=1001, amount=15.99)

    print("\n\n📋  Summary")
    print("  Cassandra     → watch history (scale)     ✓")
    print("  PostgreSQL    → payments      (ACID)      ✓")
    print("  Elasticsearch → search index  (text)      ✓")
    print("  Redis         → live session  (speed)     ✓")
    print("  No data duplicated between them!          🎯")
