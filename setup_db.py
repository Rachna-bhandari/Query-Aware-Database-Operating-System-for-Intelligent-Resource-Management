import random
import mysql.connector
from config import DB_CONFIG

config = DB_CONFIG.copy()
db_name = config.pop("database")        # connect without a database first

conn = mysql.connector.connect(**config)
cursor = conn.cursor()

cursor.execute(f"DROP DATABASE IF EXISTS {db_name}")
cursor.execute(f"CREATE DATABASE {db_name}")
cursor.execute(f"USE {db_name}")

# Small table
cursor.execute("""
    CREATE TABLE departments (
        dept_id INT PRIMARY KEY,
        dept_name VARCHAR(50)
    )
""")

# Big table (only dept_id has an extra index; salary and city do not)
cursor.execute("""
    CREATE TABLE employees (
        emp_id INT PRIMARY KEY AUTO_INCREMENT,
        name VARCHAR(50),
        dept_id INT,
        salary INT,
        city VARCHAR(30),
        INDEX idx_dept (dept_id)
    )
""")

names = ["HR", "IT", "Sales", "Finance", "Marketing",
         "Legal", "Support", "Research", "Admin", "Operations"]
departments = [(i + 1, names[i]) for i in range(10)]
cursor.executemany("INSERT INTO departments VALUES (%s, %s)", departments)

cities = ["Delhi", "Mumbai", "Dehradun", "Pune", "Chennai"]

# Insert 100,000 rows in batches of 10,000 (much faster than one by one)
for batch in range(10):
    rows = []
    for i in range(10000):
        rows.append((
            f"Employee{batch * 10000 + i}",
            random.randint(1, 10),
            random.randint(20000, 120000),
            random.choice(cities),
        ))
    cursor.executemany(
        "INSERT INTO employees (name, dept_id, salary, city) VALUES (%s, %s, %s, %s)",
        rows,
    )
    conn.commit()
    print("Inserted batch", batch + 1, "of 10")

# Refresh table statistics so EXPLAIN gives good estimates
cursor.execute("ANALYZE TABLE employees")
cursor.fetchall()

print("Done!")
cursor.close()
conn.close()
