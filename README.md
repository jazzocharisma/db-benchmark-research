# Performance Analysis of MySQL, CockroachDB, and MongoDB
## Using YCSB Benchmarking in a Containerized Docker Environment

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![Docker](https://img.shields.io/badge/Docker-Compose-blue.svg)](https://docker.com)
[![YCSB](https://img.shields.io/badge/YCSB-0.17.0-green.svg)](https://github.com/brianfrankcooper/YCSB)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red.svg)](https://streamlit.io)

## Overview

Experimental benchmark comparing three database paradigms simultaneously:

| Database | Paradigm | Peak Throughput | Avg Throughput (1M, T=4) | Avg P99 READ |
|---|---|---|---|---|
| MySQL 8.0 | RDBMS | 17,550 ops/s | 11,658 ops/s | 555 µs |
| MongoDB 7.0 | NoSQL | 11,010 ops/s | 8,149 ops/s | 962 µs |
| CockroachDB 23.2 | NewSQL | 3,205 ops/s | 2,542 ops/s | 4,071 µs |

## Key Contributions

1. First simultaneous three-paradigm (RDBMS + NewSQL + NoSQL) YCSB benchmark under Docker isolation
2. Methodological correction of Pandey (2020) — 4 identified deficiencies fixed
3. Empirical discovery: MySQL vs MongoDB rank inverts in 5 of 8 comparable configurations
4. Complete workload coverage: all 6 YCSB workloads (A–F) vs 3/6 in prior work
5. Tail-latency reporting: P95 + P99 in addition to average latency
6. Fully reproducible framework via Docker Compose

## Experimental Setup

- **Host:** AMD Ryzen 5 6600H, 16 GB RAM, Windows 11 + WSL2
- **Isolation:** 3 GB RAM + 2 vCPU per database container (Docker)
- **YCSB:** 0.17.0 (brianfrankcooper/YCSB)
- **Workloads:** A, B, C, D, E, F
- **Volumes:** Low (100K records) and High (1M records)
- **Threads:** 1, 4, 8, 16
- **Total runs:** 144 combinations

## Repository Structure
db-benchmark-research/

├── docker-compose.yml

├── Dockerfile.ycsb

├── config/

│   ├── mysql.cnf

│   ├── mysql.properties

│   ├── cockroachdb.properties

│   ├── mongodb.properties

│   └── mongod.conf

├── workloads/

│   ├── workload_a  (50% Read / 50% Update)

│   ├── workload_b  (95% Read / 5% Update)

│   ├── workload_c  (100% Read)

│   ├── workload_d  (95% Read / 5% Insert)

│   ├── workload_e  (95% Scan / 5% Insert)

│   └── workload_f  (50% Read / 50% RMW)

├── scripts/

│   ├── run_benchmark.sh

│   └── reset_db_host.sh

├── analysis/

│   ├── parse_results.py

│   ├── visualize.py

│   ├── summarize_for_analysis.py

│   └── data/

│       ├── results_raw.csv     (144 rows — primary dataset)

│       └── results_raw.xlsx

├── streamlit_app/

│   ├── app.py

│   └── requirements.txt

└── output/

├── mysql/

├── cockroachdb/

└── mongodb/

## Quick Start

### Clone and run dashboard
```bash
git clone https://github.com/YOURUSERNAME/db-benchmark-research.git
cd db-benchmark-research/streamlit_app
pip install -r requirements.txt
streamlit run app.py
```

### Reproduce benchmark
```bash
# Start all containers
docker compose up -d

# Run benchmark (each takes several hours)
docker exec bench-ycsb bash -c "bash /scripts/run_benchmark.sh mysql"
docker exec bench-ycsb bash -c "bash /scripts/run_benchmark.sh cockroachdb"
docker exec bench-ycsb bash -c "bash /scripts/run_benchmark.sh mongodb"

# Parse results
cd analysis
python3 parse_results.py

# Generate charts
python3 visualize.py
```

## Reference

This study extends and corrects:
> Pandey, R. (2020). *Performance Benchmarking and Comparison of Cloud-Based Databases MongoDB (NoSQL) vs MySQL (Relational) using YCSB*. DOI: 10.13140/RG.2.2.10789.32484

## Citation

```bibtex
@article{jazzo2025benchmark,
  title   = {Performance Analysis of MySQL, CockroachDB, and MongoDB
             Using YCSB Benchmarking in a Containerized Docker Environment},
  author  = {Jazzo, Chari},
  journal = {Scientific Journal of Informatics},
  year    = {2025}
}
```
