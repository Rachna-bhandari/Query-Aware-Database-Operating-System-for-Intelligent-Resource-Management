from analyzer import classify
from scheduler import fcfs_schedule, priority_schedule, summarize

def make_task(task_id, priority, exec_time):
    return {"id": task_id, "priority": priority, "exec_time": exec_time, "memory_mb": 10}

def test_classify():
    assert classify(10) == "LIGHT"
    assert classify(5000) == "MEDIUM"
    assert classify(100000) == "HEAVY"

def test_priority_runs_light_first():
    tasks = [make_task(1, 3, 100), make_task(2, 1, 5)]   # heavy arrives first
    order = [t["id"] for t in priority_schedule(tasks)]
    assert order == [2, 1]

def test_priority_waits_less_than_fcfs():
    tasks = [make_task(1, 3, 100), make_task(2, 1, 5), make_task(3, 1, 5)]
    assert summarize(priority_schedule(tasks))["avg_waiting"] < \
           summarize(fcfs_schedule(tasks))["avg_waiting"]
