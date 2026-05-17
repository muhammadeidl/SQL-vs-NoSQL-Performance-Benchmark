from pymongo import MongoClient, ASCENDING
import pandas as pd
import time
import json
import os

# ===== Configuration (Yapilandirma) =====

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "retail_perf"
COLLECTION = "transactions"
RESULTS_DIR = "results"
os.makedirs(RESULTS_DIR, exist_ok=True)

def get_collection():
    client = MongoClient(MONGO_URI)
    return client[DB_NAME][COLLECTION], client

# ===== Database and Indexes Setup =====
def setup():
    client = MongoClient(MONGO_URI)
    client.drop_database(DB_NAME)
    db = client[DB_NAME]
    col = db[COLLECTION]

    # Creating indexes for optimization

    col.create_index([("country", ASCENDING)])
    col.create_index([("quantity_ordered", ASCENDING)])
    client.close()
    print("[SUCCESS] MongoDB: Database and indexes created.")

# ===== Data Loading and Expansion - 1M records (Veri Yukleme ve Cogaltma) =====
def load_data(path="data/sales_data_sample.csv"):
    df = pd.read_csv(path, encoding="unicode_escape")

    # Programmatically duplicating data

    df_large = pd.concat([df] * 360, ignore_index=True)
    print(f"[INFO] Data loaded and expanded to {len(df_large):,} rows.")
    return df_large

# ===== DataFrame to JSON/Document Conversion =====
def df_to_docs(df_subset):
    docs = []
    for _, row in df_subset.iterrows():
        docs.append({
            "order_number": int(row.ORDERNUMBER),
            "product_line": str(row.PRODUCTLINE),
            "sales_amount": float(row.SALES),
            "quantity_ordered": int(row.QUANTITYORDERED),
            "status": str(row.STATUS),
            "country": str(row.COUNTRY),
            "customer_name": str(row.CUSTOMERNAME)
        })
    return docs

# ===== INSERT Performance Test =====
def test_insert(df, sizes=[10000, 100000, 1000000]):
    results = {}
    for size in sizes:
        col, client = get_collection()
        col.delete_many({})  # Clearing collection before each test

        # Converting only the required subset
        docs = df_to_docs(df.head(size))

        start = time.perf_counter()
        # Bulk insert for higher performance (Yüksek performans için toplu veri ekleme)
        col.insert_many(docs, ordered=False)
        elapsed = time.perf_counter() - start

        results[size] = {
            "time_sec": round(elapsed, 4),
            "throughput_rps": round(size / elapsed, 2)
        }
        client.close()
        print(f"   MongoDB INSERT {size:,}: {elapsed:.3f}s | {size/elapsed:.0f} rec/s")
    return results

# ===== SELECT Performance Test =====
def test_select():
    col, client = get_collection()
    results = {}

    # 1. Single record
    start = time.perf_counter()
    col.find_one({"order_number": 10107}) # bir ornek --> mevcut bir talep rakmi icin
    results["single_record"] = round(time.perf_counter() - start, 6)

    # 2. Range query
    start = time.perf_counter()
    list(col.find({"quantity_ordered": {"$gte": 20, "$lte": 50}}))
    results["range_query"] = round(time.perf_counter() - start, 4)

    # 3. Filter by country
    start = time.perf_counter()
    list(col.find({"country": "USA"}))
    results["filter_country"] = round(time.perf_counter() - start, 4)

    client.close()
    return results

# ===== UPDATE Performance Test =====
def test_update():
    col, client = get_collection()
    start = time.perf_counter()
    result = col.update_many(
        {"country": "France"},
        {"$set": {"status": "Shipped"}}
    )
    elapsed = round(time.perf_counter() - start, 4)
    client.close()
    return {"time_sec": elapsed, "rows_affected": result.modified_count}

# ===== DELETE Performance Test =====
def test_delete():
    col, client = get_collection()
    start = time.perf_counter()
    result = col.delete_many({"status": "Cancelled"})
    elapsed = round(time.perf_counter() - start, 4)
    client.close()
    return {"time_sec": elapsed, "rows_deleted": result.deleted_count}

# ===== Complex Query: Aggregation Pipeline (Karmasik Sorgu: Aggregation) =====
def test_complex_query():
    col, client = get_collection()
    # Aggregation logic equivalent to MySQL GROUP BY (MySQL GROUP BY mantigina esdeger)
    pipeline = [
        {"$group": {
            "_id": "$country",
            "total_orders": {"$sum": 1},
            "total_revenue": {"$sum": "$sales_amount"},
            "avg_quantity": {"$avg": "$quantity_ordered"}
        }},
        {"$sort": {"total_revenue": -1}}
    ]

    start = time.perf_counter()
    list(col.aggregate(pipeline))
    elapsed = round(time.perf_counter() - start, 4)
    client.close()
    return {"time_sec": elapsed}

# ===== Execution of All Performance Tests =====
def run_all():
    print("\n========== MongoDB Performance Tests ==========")
    setup()
    df = load_data()

    all_results = {}

    print("\n[1] Running INSERT Tests (10K, 100K, 1M)...")
    all_results["insert"] = test_insert(df, sizes=[10000, 100000, 1000000])

    print("\n[2] SELECT Tests (on 1M rows)...")
    all_results["select"] = test_select()
    for k, v in all_results["select"].items():
        print(f"   {k}: {v}s")

    print("\n[3] UPDATE Test...")
    all_results["update"] = test_update()
    print(f"   {all_results['update']}")

    print("\n[4] DELETE Test...")
    all_results["delete"] = test_delete()
    print(f"   {all_results['delete']}")

    print("\n[5] COMPLEX QUERY Test (Aggregation)...")
    all_results["complex"] = test_complex_query()
    print(f"   {all_results['complex']}")

    with open(f"{RESULTS_DIR}/mongodb_results.json", "w") as f:
        json.dump(all_results, f, indent=2)
    print(f"\n[DONE!] Results saved to {RESULTS_DIR}/mongodb_results.json")
    return all_results

if __name__ == "__main__":
    run_all()