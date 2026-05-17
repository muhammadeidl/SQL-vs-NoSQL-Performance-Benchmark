import mysql.connector
import pandas as pd
import time
import json
import os

# ===== Configuration (Yapilandirma) =====
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "pvullcw004k", 
}
DB_NAME = "retail_perf"
RESULTS_DIR = "results"
os.makedirs(RESULTS_DIR, exist_ok=True)

def get_connection(use_db=True):
    cfg = DB_CONFIG.copy()
    if use_db:
        cfg["database"] = DB_NAME
    return mysql.connector.connect(**cfg)

# ===== Database and Table Setup - Compatible with sales_data_sample =====
def setup():
    conn = get_connection(use_db=False)
    cur = conn.cursor()
    cur.execute(f"DROP DATABASE IF EXISTS {DB_NAME}")
    cur.execute(f"CREATE DATABASE {DB_NAME} CHARACTER SET utf8mb4")
    conn.commit()
    conn.close()

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            order_number INT,
            product_line VARCHAR(100),
            sales_amount FLOAT,
            quantity_ordered INT,
            status VARCHAR(50),
            country VARCHAR(50),
            customer_name VARCHAR(255),
            INDEX idx_country (country),
            INDEX idx_quantity (quantity_ordered)
        )
    """)
    conn.commit()
    conn.close()
    print("[SUCCESS] MySQL: Database and table created.")

# ===== Data Loading and Preprocessing - Expanding to 1M rows =====
def load_data(path="data/sales_data_sample.csv"):
    # Using appropriate encoding for Kaggle datasets
    df = pd.read_csv(path, encoding="unicode_escape")
    
    # Programmatically duplicating data to simulate large scales (10K, 100K, 1M)
    # Original dataset needs to be duplicated ~360 times to reach 1M records, (1M kayda ulasmak icin orijinal veri setinin ~360 kez cogaltilmasi gerekir)
    df_large = pd.concat([df] * 360, ignore_index=True)
    
    print(f"[INFO] Data loaded and expanded to {len(df_large):,} rows for testing.")
    return df_large

# ===== INSERT Test =====
def test_insert(df, sizes=[10000, 100000, 1000000]):
    results = {}
    for size in sizes:
        subset = df.head(size)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("TRUNCATE TABLE transactions")
        conn.commit()

        rows = [
            (int(row.ORDERNUMBER), str(row.PRODUCTLINE), float(row.SALES),
             int(row.QUANTITYORDERED), str(row.STATUS), str(row.COUNTRY),
             str(row.CUSTOMERNAME))
            for _, row in subset.iterrows()
        ]
        
        sql = """INSERT INTO transactions
                 (order_number, product_line, sales_amount, quantity_ordered,
                  status, country, customer_name)
                 VALUES (%s,%s,%s,%s,%s,%s,%s)"""

        # Splitting 1M records into batches of 10,000 records each!! >>> bolunmesi
        batch_size = 10000
        start = time.perf_counter()
        
        for i in range(0, len(rows), batch_size):
            batch = rows[i:i + batch_size]
            cur.executemany(sql, batch)
            conn.commit() # Committing each batch individually to reduce overhead
            
        elapsed = time.perf_counter() - start

        results[size] = {
            "time_sec": round(elapsed, 4),
            "throughput_rps": round(size / elapsed, 2)
        }
        conn.close()
        print(f"   MySQL INSERT {size:,}: {elapsed:.3f}s | {size/elapsed:.0f} rec/s")
    return results

# ===== SELECT Performance Test =====
def test_select():
    conn = get_connection()
    cur = conn.cursor()
    results = {}

    # 1. Single record
    start = time.perf_counter()
    cur.execute("SELECT * FROM transactions WHERE id = 500")
    cur.fetchall()
    results["single_record"] = round(time.perf_counter() - start, 6)

    # 2. Range query
    start = time.perf_counter()
    cur.execute("SELECT * FROM transactions WHERE quantity_ordered BETWEEN 20 AND 50")
    cur.fetchall()
    results["range_query"] = round(time.perf_counter() - start, 4)

    # 3. Filter by country
    start = time.perf_counter()
    cur.execute("SELECT * FROM transactions WHERE country = 'USA'")
    cur.fetchall()
    results["filter_country"] = round(time.perf_counter() - start, 4)

    conn.close()
    return results

# ===== UPDATE Performance Test =====
def test_update():
    conn = get_connection()
    cur = conn.cursor()
    start = time.perf_counter()
    cur.execute("UPDATE transactions SET status = 'Shipped' WHERE country = 'France'")
    conn.commit()
    elapsed = round(time.perf_counter() - start, 4)
    affected = cur.rowcount
    conn.close()
    return {"time_sec": elapsed, "rows_affected": affected}

# ===== DELETE Test =====
def test_delete():
    conn = get_connection()
    cur = conn.cursor()
    start = time.perf_counter()
    cur.execute("DELETE FROM transactions WHERE status = 'Cancelled'")
    conn.commit()
    elapsed = round(time.perf_counter() - start, 4)
    affected = cur.rowcount
    conn.close()
    return {"time_sec": elapsed, "rows_deleted": affected}

# ===== Complex Query: Aggregation =====
def test_complex_query():
    conn = get_connection()
    cur = conn.cursor()
    start = time.perf_counter()
    cur.execute("""
        SELECT country,
               COUNT(*) AS total_orders,
               SUM(sales_amount) AS total_revenue,
               AVG(quantity_ordered) AS avg_quantity
        FROM transactions
        GROUP BY country
        ORDER BY total_revenue DESC
    """)
    cur.fetchall()
    elapsed = round(time.perf_counter() - start, 4)
    conn.close()
    return {"time_sec": elapsed}

# ===== Execution of All Performance Tests =====
def run_all():
    print("\n========== MySQL Performance Tests ==========")
    setup()
    df = load_data()

    all_results = {}

    print("\n[1] Running INSERT Tests (10K, 100K, 1M)...")
    # Note!!!!! --> 1M records may take around 2 minutes in MySQL even with executemany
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

    print("\n[5] COMPLEX QUERY Test...")
    all_results["complex"] = test_complex_query()
    print(f"   {all_results['complex']}")

    with open(f"{RESULTS_DIR}/mysql_results.json", "w") as f:
        json.dump(all_results, f, indent=2)
    print(f"\n[DONE!] Results saved to {RESULTS_DIR}/mysql_results.json")
    return all_results

if __name__ == "__main__":
    run_all()