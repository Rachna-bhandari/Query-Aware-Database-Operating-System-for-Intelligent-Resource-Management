SAMPLE_QUERIES = [
    "SELECT * FROM employees WHERE salary > 50000",
    "SELECT dept_id, AVG(salary) FROM employees GROUP BY dept_id",
    "SELECT * FROM departments",
    "SELECT * FROM employees WHERE emp_id = 500",
    "SELECT e.name, d.dept_name FROM employees e JOIN departments d ON e.dept_id = d.dept_id",
    "SELECT * FROM employees WHERE emp_id BETWEEN 20000 AND 24000",
    "SELECT * FROM employees WHERE emp_id BETWEEN 1 AND 5000",
    "SELECT * FROM departments WHERE dept_id = 2",
    "SELECT COUNT(*) FROM employees WHERE city = 'Delhi'",
    "SELECT * FROM employees WHERE emp_id = 99999",
    "SELECT city, MAX(salary) FROM employees GROUP BY city",
    "SELECT * FROM employees WHERE emp_id BETWEEN 60000 AND 63000",
]
