# SQL vs NoSQL Performance Benchmark 🚀

![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python)
![MySQL](https://img.shields.io/badge/MySQL-00000F?style=for-the-badge&logo=mysql&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-4EA94B?style=for-the-badge&logo=mongodb&logoColor=white)

A comprehensive performance benchmarking tool designed to evaluate and compare the execution speed and efficiency of Relational (MySQL) and Non-Relational (MongoDB) databases. 

This project runs a series of intensive data operations (Insertions, Selections, Updates, Deletions, and Complex Queries) on datasets ranging from 10,000 to 1,000,000 records to identify the strengths and weaknesses of each database model under heavy load.

## 📊 Project Overview

The objective of this project is to provide a real-world performance comparison between **MySQL** (Relational Database) and **MongoDB** (NoSQL Database). 

### Key Features
- **Bulk Insertions:** Tests scaling performance by inserting 10k, 100k, and 1 Million rows/documents.
- **Querying:** Evaluates read speeds for single-record retrieval, range queries, and filtered queries.
- **Data Manipulation:** Tests `UPDATE` and `DELETE` operations.
- **Complex Aggregations:** Benchmarks complex queries (e.g., aggregations and joins/lookups).
- **Automated Reporting:** Generates a detailed text report and visualizations (bar charts) of the results.

## 📂 Project Structure

```
.
├── mysql_tests.py         # MySQL connection, setup, and benchmarking logic
├── mongodb_tests.py       # MongoDB connection, setup, and benchmarking logic
├── run_all.py             # Main execution script that runs tests and generates charts
├── results/               # Auto-generated directory containing reports and charts
│   ├── mysql_results.json # Raw JSON results for MySQL
│   ├── mongodb_results.json # Raw JSON results for MongoDB
│   ├── final_performance_report.txt # Summary text report
│   └── plot_*.png         # Visual comparison charts
└── README.md              # Project documentation
```

## ⚙️ Prerequisites

To run this benchmark locally, you will need:
1. **Python 3.8+**
2. **MySQL Server** (Running on `localhost:3306`, with root password `admin` or modify `mysql_tests.py` credentials).
3. **MongoDB Server** (Running on `localhost:27017` without authentication, or modify `mongodb_tests.py`).
4. **Python Dependencies:**
   ```bash
   pip install pymysql pymongo matplotlib psutil numpy
   ```

## 🚀 How to Run

1. Clone the repository:
   ```bash
   git clone https://github.com/muhammadeidl/SQL-vs-NoSQL-Performance-Benchmark.git
   cd SQL-vs-NoSQL-Performance-Benchmark
   ```

2. Start the benchmark:
   ```bash
   python run_all.py
   ```

3. (Optional) If you already generated the JSON data and only want to recreate the charts and reports:
   ```bash
   python run_all.py --load
   ```

All visual charts and the textual report will be saved automatically in the `results/` folder.

## 🏆 Performance Results (1 Million Records)

Below is a summary of the benchmark results executed on this machine.

### 1. System Resource Usage
During the analysis, the system was performing at:
- **CPU Usage:** `1.2%`
- **RAM Usage:** `39.5%` (approx. 6.4GB / 16.2GB)

### 2. Bulk Insertions (Write Performance)
MongoDB significantly outperforms MySQL in massive bulk insertions, showcasing the lack of strict schema and relations overhead.

| Size | MySQL Time (s) | MongoDB Time (s) | MySQL (Rec/s) | MongoDB (Rec/s) |
| :--- | :--- | :--- | :--- | :--- |
| **10,000** | 0.62 | 0.14 | 15,930 | 67,699 |
| **100,000** | 5.89 | 1.28 | 16,971 | 77,535 |
| **1,000,000** | 42.39 | 13.72 | 23,587 | 72,879 |

![Insertions](results/plot_insert.png)

### 3. Read Operations (Select)
MySQL shows extreme stability and speed on precisely indexed single-record lookups, while MongoDB scales beautifully when filtering across large datasets (e.g., Country filtering).

| Query Type | MySQL Time (s) | MongoDB Time (s) |
| :--- | :--- | :--- |
| **Single Record** | 0.013 | 0.033 |
| **Range Query** | 3.05 | 5.60 |
| **Filter Country** | 2.30 | 1.78 |

![Selections](results/plot_select.png)

### 4. Updates, Deletes, & Complex Queries
MongoDB proved faster for complex data aggregations and mass updates, whereas MySQL was surprisingly competitive in range deletions.

| Operation | MySQL Time (s) | MongoDB Time (s) |
| :--- | :--- | :--- |
| **Update** | 0.58 | 1.00 |
| **Delete** | 2.02 | 1.24 |
| **Complex Query** | 3.48 | 0.92 |

![Summary](results/plot_summary.png)

## 🎯 Conclusion
- **Bulk Insertion (1M):** **MongoDB** performed better. Speed ratio: `3.09x`.
- **Complex Aggregation:** **MongoDB** was significantly more efficient in processing group operations.
- **SELECT Operations:** **MySQL** showed high stability in single record indexing, while **MongoDB** excelled in large country-based filtering.

Relational databases (MySQL) remain the kings of rigidly structured, single-record lookup architectures, but NoSQL (MongoDB) dominates in high-throughput data ingestion and aggregations over massive collections.

---
*Created by [Muhammad Eidl](https://github.com/muhammadeidl)*
