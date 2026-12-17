import heapq
import time
from analyzer import analyze_query

FCFS_MEMORY_MB = 100     # FCFS gives every query the same fixed memory

def prepare_tasks(cursor, queries, light_limit=1000, heavy_limit=30000):
    """Analyze each query and measure how long it really takes."""
    tasks = []
    for number, sql in enumerate(queries, start=1):
        try:
            task = analyze_query(cursor, sql, light_limit, heavy_limit)
            task["id"] = number

            start = time.perf_counter()
            cursor.execute(sql)
            cursor.fetchall()
            task["exec_time"] = (time.perf_counter() - start) * 1000   # in ms
        except Exception as error:
            raise ValueError(f"Query {number} failed: {error}")

        tasks.append(task)
    return tasks

def run_in_order(ordered_tasks, fixed_memory=None):
    """Run tasks one after another and record start/end/waiting times."""
    clock = 0.0
    timeline = []
    for task in ordered_tasks:
        row = dict(task)
        row["start"] = clock
        row["end"] = clock + task["exec_time"]
        row["waiting"] = row["start"]                  # everyone arrived at time 0
        row["memory_allocated"] = fixed_memory or task["memory_mb"]
        clock = row["end"]
        timeline.append(row)
    return timeline

def fcfs_schedule(tasks, memory_mb=FCFS_MEMORY_MB):
    """Baseline: first come, first served."""
    return run_in_order(tasks, fixed_memory=memory_mb)

def priority_schedule(tasks):
    """Query-aware: LIGHT first, then MEDIUM, then HEAVY (using a heap)."""
    heap = []
    for task in tasks:
        heapq.heappush(heap, (task["priority"], task["id"], task))

    ordered = []
    while heap:
        priority, task_id, task = heapq.heappop(heap)
        ordered.append(task)
    return run_in_order(ordered)

def summarize(timeline):
    n = len(timeline)
    return {
        "total_time": timeline[-1]["end"],
        "avg_waiting": sum(t["waiting"] for t in timeline) / n,
        "avg_turnaround": sum(t["end"] for t in timeline) / n,
        "avg_memory": sum(t["memory_allocated"] for t in timeline) / n,
    }
