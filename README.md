# Query-Aware Database Operating System for Intelligent Resource Management

**Team: THE INVINCIBLES** — Rachna Bhandari (Lead), Dipesh, Lalita Bohra, Komal Pandey

A Python + MySQL simulator that makes an "operating system" aware of what a SQL query needs
*before* running it. Each query is analysed with MySQL `EXPLAIN`, labelled **LIGHT / MEDIUM / HEAVY**,
and scheduled by a priority scheduler. We compare it with a plain **First-Come-First-Served (FCFS)** scheduler.

## How it works

```
SQL queries -> Query Analyzer (EXPLAIN + score) -> Scheduler (priority heap) -> run on MySQL -> graphs + dashboard
```

| Rows estimated by EXPLAIN | Label  | Priority | Memory given |
|---------------------------|--------|----------|--------------|
| fewer than 1,000          | LIGHT  | 1 (first)| 10 MB        |
| 1,000 – 29,999            | MEDIUM | 2        | 50 MB        |
| 30,000 or more            | HEAVY  | 3 (last) | 150 MB       |

FCFS runs queries in arrival order and gives each one a fixed 100 MB.

## Files

| File | Purpose |
|------|---------|
| `config.py` | Database connection settings |
| `setup_db.py` | Creates the database, tables and 100,000 sample rows |
| `analyzer.py` | Runs EXPLAIN and classifies a query |
| `scheduler.py` | FCFS scheduler, priority scheduler, summary numbers |
| `queries.py` | Sample test queries |
| `compare.py` | Runs both schedulers, prints a table, saves `results.png` |
| `app.py` | Streamlit dashboard (frontend): sidebar settings, timeline chart, tabs, CSV download |
| `.streamlit/config.toml` | Dashboard colour theme |
| `test_project.py` | Automated tests |

## Setup

1. Install Python 3.10+, Git and **XAMPP**. Open XAMPP and **Start MySQL**.
2. Create a virtual environment and install packages:
   ```bash
   python -m venv venv
   venv\Scripts\activate            # Windows   (Mac/Linux: source venv/bin/activate)
   pip install -r requirements.txt
   ```
3. If your MySQL root user has a password, put it in `config.py`.
4. Create the data (takes a few seconds):
   ```bash
   python setup_db.py
   ```

## Run

```bash
python compare.py          # prints comparison table + saves results.png
python -m streamlit run app.py   # opens the dashboard in your browser
python -m pytest           # runs the tests
```

## Dashboard features

- Sidebar sliders to change the LIGHT / HEAVY row limits and the FCFS memory, then re-run
- Pick sample queries or type your own SQL
- Timeline (Gantt) chart of both schedulers: hover, zoom and pan
- Metric cards, comparison bar charts, filterable query table, execution-order tables
- Download all results as CSV

## Results (fill in from your own run)

| Metric | FCFS | Query-Aware |
|--------|------|-------------|
| Total time (ms) | | |
| Avg waiting time (ms) | | |
| Avg turnaround (ms) | | |
| Avg memory (MB) | | |

On a single simulated CPU the total time is the same for both schedulers (the same work is done).
The improvement is in **average waiting time and turnaround**, because short queries no longer wait behind heavy ones.

## Team work split

| Task | Members |
|------|---------|
| Database + sample data | Lalita Bohra, Komal Pandey |
| Query Analyzer | Rachna Bhandari, Komal Pandey |
| Scheduler / Resource Manager | Dipesh, Rachna Bhandari |
| Dashboard | Dipesh, Rachna Bhandari |
| Comparison + graphs | Lalita Bohra, Dipesh |

## Troubleshooting

- *Can't connect to MySQL*: MySQL is not started in XAMPP, or the password in `config.py` is wrong.
- *ModuleNotFoundError*: activate the virtual environment and run `pip install -r requirements.txt`.
- XAMPP actually ships MariaDB; `EXPLAIN` works the same for this project.
