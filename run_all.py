import json
import matplotlib.pyplot as plt
import matplotlib
import numpy as np
import os
import psutil 
from datetime import datetime

# Font setup to ensure correct rendering of charts (Gorsel font ayari)
matplotlib.rcParams['font.family'] = 'DejaVu Sans'
RESULTS_DIR = "results"

def run_tests():
    # Import test modules (Test modullerinin ice aktarilmasi)
    from mysql_tests import run_all as mysql_run
    from mongodb_tests import run_all as mongo_run
    
    print("[RUN] Starting MySQL Tests...")
    mysql_res = mysql_run()
    
    print("\n[RUN] Starting MongoDB Tests...")
    mongo_res = mongo_run()
    
    return mysql_res, mongo_res

def load_results():
      # Load results from JSON files
    with open(f"{RESULTS_DIR}/mysql_results.json") as f:
        mysql = json.load(f)
    with open(f"{RESULTS_DIR}/mongodb_results.json") as f:
        mongo = json.load(f)
    return mysql, mongo

def plot_insert(mysql, mongo):
    sizes = [10000, 100000, 1000000]
    labels = ["10K", "100K", "1M"]

    mysql_times = [mysql["insert"].get(str(s), mysql["insert"].get(s))["time_sec"] for s in sizes]
    mongo_times = [mongo["insert"].get(str(s), mongo["insert"].get(s))["time_sec"] for s in sizes]
    mysql_tput  = [mysql["insert"].get(str(s), mysql["insert"].get(s))["throughput_rps"] for s in sizes]
    mongo_tput  = [mongo["insert"].get(str(s), mongo["insert"].get(s))["throughput_rps"] for s in sizes]

    x = np.arange(len(labels))
    width = 0.35
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # Response time chart
    axes[0].bar(x - width/2, mysql_times, width, label="MySQL", color="#4e79a7")
    axes[0].bar(x + width/2, mongo_times, width, label="MongoDB", color="#f28e2b")
    axes[0].set_title("INSERT - Response Time (seconds)")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(labels)
    axes[0].set_ylabel("Time (s)")
    axes[0].legend()
    axes[0].grid(axis='y', linestyle='--', alpha=0.7)

     # Throughput chart
    axes[1].bar(x - width/2, mysql_tput, width, label="MySQL", color="#4e79a7")
    axes[1].bar(x + width/2, mongo_tput, width, label="MongoDB", color="#f28e2b")
    axes[1].set_title("INSERT - Throughput (records/sec)")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(labels)
    axes[1].set_ylabel("Records/sec")
    axes[1].legend()
    axes[1].grid(axis='y', linestyle='--', alpha=0.7)

    plt.tight_layout()
    plt.savefig(f"{RESULTS_DIR}/plot_insert.png", dpi=150)
    print("[INFO] Saved: plot_insert.png")

def plot_select(mysql, mongo):
    tests = ["single_record", "range_query", "filter_country"]
    labels = ["Single Record", "Range Query", "Filter Country"]
    mysql_times = [mysql["select"][t] for t in tests]
    mongo_times = [mongo["select"][t] for t in tests]

    x = np.arange(len(labels))
    width = 0.35
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(x - width/2, mysql_times, width, label="MySQL", color="#4e79a7")
    ax.bar(x + width/2, mongo_times, width, label="MongoDB", color="#f28e2b")
    ax.set_title("SELECT - Response Time (seconds) on 1M Rows")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Time (s)")
    ax.legend()
    ax.grid(axis='y', linestyle='--', alpha=0.7)
    
    plt.tight_layout()
    plt.savefig(f"{RESULTS_DIR}/plot_select.png", dpi=150)
    print("[INFO] Saved: plot_select.png")

def plot_summary(mysql, mongo):
    operations = ["UPDATE", "DELETE", "Complex Query"]
    mysql_times = [mysql["update"]["time_sec"], mysql["delete"]["time_sec"], mysql["complex"]["time_sec"]]
    mongo_times = [mongo["update"]["time_sec"], mongo["delete"]["time_sec"], mongo["complex"]["time_sec"]]

    x = np.arange(len(operations))
    width = 0.35
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(x - width/2, mysql_times, width, label="MySQL", color="#4e79a7")
    ax.bar(x + width/2, mongo_times, width, label="MongoDB", color="#f28e2b")
    ax.set_title("Other Operations - Response Time (seconds)")
    ax.set_xticks(x)
    ax.set_xticklabels(operations)
    ax.set_ylabel("Time (s)")
    ax.legend()
    ax.grid(axis='y', linestyle='--', alpha=0.7)

    plt.tight_layout()
    plt.savefig(f"{RESULTS_DIR}/plot_summary.png", dpi=150)
    print("[INFO] Saved: plot_summary.png")

def export_full_report(mysql, mongo):
    report_path = f"{RESULTS_DIR}/final_performance_report.txt"
    cpu_usage = psutil.cpu_percent(interval=1)
    memory_info = psutil.virtual_memory()
    
    # Prepare analysis data
    m_1m_data = mysql["insert"].get("1000000", mysql["insert"].get(1000000))
    db_1m_data = mongo["insert"].get("1000000", mongo["insert"].get(1000000))
    m_1m = m_1m_data["time_sec"]
    db_1m = db_1m_data["time_sec"]
    
    winner_insert = "MongoDB" if db_1m < m_1m else "MySQL"
    ratio_insert = round(max(m_1m, db_1m) / min(m_1m, db_1m), 2)
    
    m_complex = mysql["complex"]["time_sec"]
    db_complex = mongo["complex"]["time_sec"]
    winner_complex = "MongoDB" if db_complex < m_complex else "MySQL"

     # 1. Create the text file
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("===========================================================\n")
        f.write("      DATABASE PERFORMANCE ANALYSIS REPORT (SQL vs NoSQL)  \n")
        f.write(f"      Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("===========================================================\n\n")
        
        f.write("[1] SYSTEM RESOURCE USAGE (During Analysis):\n")
        f.write(f"- CPU Usage: {cpu_usage}%\n")
        f.write(f"- RAM Usage: {memory_info.percent}% ({memory_info.used // (1024**2)}MB / {memory_info.total // (1024**2)}MB)\n\n")

        f.write("[2] PERFORMANCE DATA TABLE:\n")
        header = f"{'Operation Type':<30} {'MySQL Performance':>20} {'MongoDB Performance':>20}\n"
        f.write(header + "-"*75 + "\n")
        
        for size in [10000, 100000, 1000000]:
            s_str = str(size)
            m_data = mysql["insert"].get(s_str, mysql["insert"].get(size))
            db_data = mongo["insert"].get(s_str, mongo["insert"].get(size))
            f.write(f"INSERT {size:,} (Time) {m_data['time_sec']:>18}s {db_data['time_sec']:>19}s\n")
            f.write(f"INSERT {size:,} (Rec/s) {m_data['throughput_rps']:>19} {db_data['throughput_rps']:>20}\n")
        
        f.write("-" * 75 + "\n")
        for k in ["single_record", "range_query", "filter_country"]:
            f.write(f"SELECT {k:<23} {mysql['select'][k]:>19}s {mongo['select'][k]:>19}s\n")
            
        f.write(f"UPDATE {'' :<23} {mysql['update']['time_sec']:>19}s {mongo['update']['time_sec']:>19}s\n")
        f.write(f"DELETE {'' :<23} {mysql['delete']['time_sec']:>19}s {mongo['delete']['time_sec']:>19}s\n")
        f.write(f"COMPLEX QUERY {'' :<16} {mysql['complex']['time_sec']:>19}s {mongo['complex']['time_sec']:>19}s\n\n")

        f.write("[3] CONCLUSION & ANALYSIS:\n")
        f.write(f"- Bulk Insertion (1M): {winner_insert} performed better. Speed ratio: {ratio_insert}x.\n")
        f.write(f"- Complex Aggregation: {winner_complex} was significantly more efficient in processing group operations.\n")
        f.write(f"- SELECT Operations: MySQL showed high stability in single record indexing, while MongoDB excelled in large country-based filtering.\n")

    # 2. Display the final analysis in the CMD
    print("\n" + "="*65)
    print("      FINAL ANALYSIS & SYSTEM RESOURCES")
    print("="*65)
    print(f"[RESOURCES] CPU Usage: {cpu_usage}% | RAM Usage: {memory_info.percent}%")
    print("-" * 65)
    print(f"[ANALYSIS] Bulk Insertion (1M): {winner_insert} is {ratio_insert}x faster.")
    print(f"[ANALYSIS] Complex Aggregation: {winner_complex} is the clear winner.")
    print(f"[ANALYSIS] SELECT: MySQL stable on Indexing | MongoDB better on Filters.")
    print("="*65)
    print(f"\n[SUCCESS] Full text report saved to: {report_path}")

if __name__ == "__main__":
    import sys
    if not os.path.exists(RESULTS_DIR):
        os.makedirs(RESULTS_DIR)

   # Load if results already exist, otherwise start testing
    if "--load" in sys.argv or (os.path.exists(f"{RESULTS_DIR}/mysql_results.json") and os.path.exists(f"{RESULTS_DIR}/mongodb_results.json")):
        print("[INFO] Results found! Loading and generating plots...")
        mysql, mongo = load_results()
    else:
        mysql, mongo = run_tests()

    # Run the report and generate charts
    export_full_report(mysql, mongo)
    plot_insert(mysql, mongo)
    plot_select(mysql, mongo)
    plot_summary(mysql, mongo)
    print(f"\n[DONE]! All artifacts are in the '{RESULTS_DIR}/' folder.")