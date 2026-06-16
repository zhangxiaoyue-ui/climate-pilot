"""Seed the MVP data store with sample users and sessions."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.database import user_store, session_store, feedback_store
from datetime import datetime


def seed():
    now = datetime.utcnow().isoformat()

    # Sample users
    users = [
        {
            "id": "user-001",
            "gender": "female",
            "city": "北京",
            "cold_tolerance": "low",
            "dress_style": "minimalist",
            "commute_type": "subway",
            "activity": "office",
            "created_at": now,
            "updated_at": now,
        },
        {
            "id": "user-002",
            "gender": "male",
            "city": "上海",
            "cold_tolerance": "medium",
            "dress_style": "street",
            "commute_type": "biking",
            "activity": "mixed",
            "created_at": now,
            "updated_at": now,
        },
        {
            "id": "user-003",
            "gender": "female",
            "city": "广州",
            "cold_tolerance": "high",
            "dress_style": "casual",
            "commute_type": "walking",
            "activity": "social",
            "created_at": now,
            "updated_at": now,
        },
    ]

    for u in users:
        user_store.upsert("id", u["id"], u)

    print(f"Seeded {len(users)} users.")
    print("Sample user IDs: user-001, user-002, user-003")


if __name__ == "__main__":
    seed()
