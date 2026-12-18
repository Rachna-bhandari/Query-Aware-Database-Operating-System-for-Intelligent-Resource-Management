LEVEL_PRIORITY = {"LIGHT": 1, "MEDIUM": 2, "HEAVY": 3}
LEVEL_MEMORY_MB = {"LIGHT": 10, "MEDIUM": 50, "HEAVY": 150}

def classify(rows, light_limit=1000, heavy_limit=30000):
    if rows < light_limit:
        return "LIGHT"
    if rows < heavy_limit:
        return "MEDIUM"
    return "HEAVY"

def analyze_query(cursor, sql, light_limit=1000, heavy_limit=30000):
    cursor.execute("EXPLAIN " + sql)
    plan = cursor.fetchall()

    estimated_rows = 1
    for step in plan:
        estimated_rows = estimated_rows * int(step.get("rows") or 1)

    level = classify(estimated_rows, light_limit, heavy_limit)
    return {
        "sql": sql,
        "rows": estimated_rows,
        "access_type": plan[0].get("type"),
        "key": plan[0].get("key"),
        "level": level,
        "priority": LEVEL_PRIORITY[level],
        "memory_mb": LEVEL_MEMORY_MB[level],
    }
