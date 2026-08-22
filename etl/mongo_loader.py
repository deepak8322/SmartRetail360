# ============================================
# SmartRetail 360 — Night 3
# File: etl/mongo_loader.py
# Purpose: Load reviews into MongoDB Atlas
# ============================================

import json
import os
from pymongo import MongoClient
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# ─────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)
REVIEWS_PATH = os.path.join(
    BASE_DIR, "data", "reviews.json"
)


# ─────────────────────────────────────────
# STEP 1: CONNECT TO MONGODB
# MongoClient = opens connection to MongoDB
# ping = tests if connection works
# ─────────────────────────────────────────
def get_mongo_client():
    print("\n" + "="*55)
    print("🍃 STEP 1: CONNECTING TO MONGODB ATLAS")
    print("="*55)

    mongo_uri = os.getenv('MONGO_URI')

    if not mongo_uri:
        raise ValueError(
            "MONGO_URI not found in .env file!"
        )

    # Create connection
    client = MongoClient(mongo_uri)

    # Test connection with ping
    client.admin.command('ping')
    print("✅ Successfully connected to MongoDB!")
    print(f"   Host: {mongo_uri.split('@')[1].split('/')[0]}")

    return client


# ─────────────────────────────────────────
# STEP 2: LOAD REVIEWS FROM JSON FILE
# Same JSON file from Night 1
# ─────────────────────────────────────────
def load_reviews_from_json(path):
    print("\n" + "="*55)
    print("📂 STEP 2: LOADING REVIEWS FROM JSON")
    print("="*55)

    with open(path, "r") as f:
        reviews = json.load(f)

    print(f"✅ Reviews loaded: {len(reviews)}")
    print(f"\n📋 Sample review structure:")
    print(f"   product_id  : {reviews[0]['product_id']}")
    print(f"   product_name: {reviews[0]['product_name']}")
    print(f"   reviewer    : {reviews[0]['reviewer']}")
    print(f"   rating      : {reviews[0]['rating']}")
    print(f"   review_text : {reviews[0]['review_text'][:50]}...")
    print(f"   date        : {reviews[0]['date']}")

    return reviews


# ─────────────────────────────────────────
# STEP 3: INSERT INTO MONGODB
# delete_many({}) = clear existing data
# insert_many() = bulk insert all reviews
# ─────────────────────────────────────────
def insert_reviews(client, reviews):
    print("\n" + "="*55)
    print("📥 STEP 3: INSERTING INTO MONGODB")
    print("="*55)

    # Get database and collection
    db_name = os.getenv('MONGO_DB', 'smartretail')
    col_name = os.getenv('MONGO_COLLECTION', 'reviews')

    db = client[db_name]
    collection = db[col_name]

    # Clear existing to avoid duplicates
    deleted = collection.delete_many({})
    print(f"🗑️  Cleared old data: {deleted.deleted_count} docs")

    # Insert all 24 reviews at once
    result = collection.insert_many(reviews)
    print(f"✅ Inserted: {len(result.inserted_ids)} reviews")
    print(f"   Database  : {db_name}")
    print(f"   Collection: {col_name}")

    return collection


# ─────────────────────────────────────────
# STEP 4: VERIFY DATA IN MONGODB
# Various queries to confirm data is correct
# ─────────────────────────────────────────
def verify_data(collection):
    print("\n" + "="*55)
    print("🔍 STEP 4: VERIFYING DATA")
    print("="*55)

    # Total count
    total = collection.count_documents({})
    print(f"✅ Total documents: {total}")

    # Count by rating
    print(f"\n⭐ Reviews by rating:")
    for star in range(1, 6):
        count = collection.count_documents(
            {"rating": star}
        )
        bar = "█" * count
        print(f"   {star}⭐ : {bar} ({count})")

    # Find best rated products
    print(f"\n🏆 Average rating by product:")
    pipeline = [
        {"$group": {
            "_id": "$product_name",
            "avg_rating": {"$avg": "$rating"},
            "total_reviews": {"$sum": 1}
        }},
        {"$sort": {"avg_rating": -1}},
        {"$limit": 5}
    ]
    results = list(collection.aggregate(pipeline))
    for r in results:
        stars = "⭐" * round(r['avg_rating'])
        print(f"   {r['_id'][:22]:<22} "
              f"{stars} ({r['avg_rating']:.1f})"
              f" — {r['total_reviews']} reviews")

    # Find negative reviews
    print(f"\n⚠️  Low rated reviews (1-2 stars):")
    bad_reviews = collection.find(
        {"rating": {"$lte": 2}},
        {"product_name": 1,
         "reviewer": 1,
         "rating": 1,
         "review_text": 1,
         "_id": 0}
    )
    for r in bad_reviews:
        print(f"   {r['reviewer']:<12} "
              f"{'⭐' * r['rating']:<3} "
              f"{r['product_name']:<22} "
              f"— {r['review_text'][:35]}...")


# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("\n🚀 SmartRetail 360 — Night 3: MongoDB")
    print("=" * 55)

    client = get_mongo_client()
    reviews = load_reviews_from_json(REVIEWS_PATH)
    collection = insert_reviews(client, reviews)
    verify_data(collection)
    client.close()

    print("\n" + "="*55)
    print("✅ MONGODB COMPLETE!")
    print("="*55)
    print(f"   Reviews stored : 24")
    print(f"   Database       : smartretail")
    print(f"   Collection     : reviews")
    print(f"   Cloud          : MongoDB Atlas")
    print("="*55)