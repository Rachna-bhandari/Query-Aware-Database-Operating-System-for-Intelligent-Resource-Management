import matplotlib
matplotlib.use("Agg")          # draw without opening a window
import pandas as pd
import matplotlib.pyplot as plt
from config import get_connection
from queries import SAMPLE_QUERIES
from scheduler import prepare_tasks, fcfs_schedule, priority_schedule, summarize

def run_comparison(queries, light_limit=1000, heavy_limit=30000, fcfs_memory=100):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        tasks = prepare_tasks(cursor, queries, light_limit, heavy_limit)
    finally:
        cursor.close()
        conn.close()

    fcfs = fcfs_schedule(tasks, fcfs_memory)
    smart = priority_schedule(tasks)
    return fcfs, smart, summarize(fcfs), summarize(smart)

def make_charts(fcfs_sum, smart_sum):
    titles = ["Total Time (ms)", "Avg Waiting Time (ms)", "Avg Memory (MB)"]
    keys = ["total_time", "avg_waiting", "avg_memory"]

    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    for ax, title, key in zip(axes, titles, keys):
        ax.bar(["FCFS", "Query-Aware"], [fcfs_sum[key], smart_sum[key]],
               color=["gray", "green"])
        ax.set_title(title)
    plt.tight_layout()
    return fig

if __name__ == "__main__":
    fcfs, smart, fcfs_sum, smart_sum = run_comparison(SAMPLE_QUERIES)

    table = pd.DataFrame({"FCFS": fcfs_sum, "Query-Aware": smart_sum})
    print(table.round(2))

    make_charts(fcfs_sum, smart_sum).savefig("results.png")
    print("Graph saved as results.png")
