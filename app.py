
from flask import Flask, render_template, request, jsonify, send_file, make_response
import mysql.connector
from mysql.connector import Error
import csv
from io import StringIO

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # In production, use a real secret key

# Database configuration (matches db.py)
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'Vaishu@123',
    'database': 'employee_management'
}

def get_db_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Database connection error: {e}")
        return None

# --- Frontend Routes ---
@app.route('/')
def index():
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/employees')
def employees():
    return render_template('employees.html')

@app.route('/attendance')
def attendance():
    return render_template('attendance.html')

@app.route('/leave')
def leave():
    return render_template('leave.html')

@app.route('/salary')
def salary():
    return render_template('salary.html')

@app.route('/reports')
def reports():
    return render_template('reports.html')

@app.route('/departments')
def departments():
    return render_template('departments.html')

# --- API Routes ---

# Login API
@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    if username == 'admin' and password == 'admin123':
        return jsonify({'success': True, 'message': 'Login successful!'})
    return jsonify({'success': False, 'message': 'Invalid username or password!'})

# Dashboard Stats API
@app.route('/api/dashboard/stats')
def get_dashboard_stats():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) as total_employees FROM Employees")
        total_employees = cursor.fetchone()['total_employees']
        
        cursor.execute("SELECT COUNT(*) as total_departments FROM Departments")
        total_departments = cursor.fetchone()['total_departments']
        
        cursor.execute("SELECT COUNT(*) as today_attendance FROM Attendance WHERE attendance_date = CURDATE()")
        today_attendance = cursor.fetchone()['today_attendance']
        
        cursor.execute("SELECT COUNT(*) as pending_leaves FROM Leaves WHERE status = 'Pending'")
        pending_leaves = cursor.fetchone()['pending_leaves']
        
        return jsonify({
            'total_employees': total_employees,
            'total_departments': total_departments,
            'today_attendance': today_attendance,
            'pending_leaves': pending_leaves
        })
    finally:
        conn.close()

# --- Departments API ---
@app.route('/api/departments', methods=['GET', 'POST'])
def departments_api():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor(dictionary=True)
        if request.method == 'GET':
            cursor.execute("SELECT * FROM Departments")
            departments = cursor.fetchall()
            return jsonify(departments)
        elif request.method == 'POST':
            data = request.json
            cursor.execute(
                "INSERT INTO Departments (department_name, location) VALUES (%s, %s)",
                (data['department_name'], data['location'])
            )
            conn.commit()
            return jsonify({'success': True, 'id': cursor.lastrowid})
    finally:
        conn.close()

@app.route('/api/departments/<int:dept_id>', methods=['PUT', 'DELETE'])
def department_api(dept_id):
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor()
        if request.method == 'PUT':
            data = request.json
            cursor.execute(
                "UPDATE Departments SET department_name=%s, location=%s WHERE department_id=%s",
                (data['department_name'], data['location'], dept_id)
            )
            conn.commit()
            return jsonify({'success': True})
        elif request.method == 'DELETE':
            cursor.execute("DELETE FROM Departments WHERE department_id=%s", (dept_id,))
            conn.commit()
            return jsonify({'success': True})
    finally:
        conn.close()

# --- Employees API ---
@app.route('/api/employees', methods=['GET', 'POST'])
def employees_api():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor(dictionary=True)
        if request.method == 'GET':
            search = request.args.get('search', '').strip()
            query = """
                SELECT e.*, d.department_name 
                FROM Employees e 
                JOIN Departments d ON e.department_id = d.department_id
            """
            params = []
            if search:
                query += " WHERE e.first_name LIKE %s OR e.last_name LIKE %s OR CONCAT(e.first_name, ' ', e.last_name) LIKE %s"
                params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])
            query += " ORDER BY e.employee_id ASC"
            cursor.execute(query, params)
            employees = cursor.fetchall()
            return jsonify(employees)
        elif request.method == 'POST':
            data = request.json
            cursor.execute("""
                INSERT INTO Employees 
                (first_name, last_name, gender, dob, phone, email, address, hire_date, department_id, designation, basic_salary)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                data['first_name'], data['last_name'], data['gender'], data['dob'],
                data['phone'], data['email'], data['address'], data['hire_date'],
                data['department_id'], data['designation'], data['basic_salary']
            ))
            conn.commit()
            return jsonify({'success': True, 'id': cursor.lastrowid})
    finally:
        conn.close()

@app.route('/api/employees/<int:emp_id>', methods=['PUT', 'DELETE'])
def employee_api(emp_id):
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor()
        if request.method == 'PUT':
            data = request.json
            cursor.execute("""
                UPDATE Employees SET 
                first_name=%s, last_name=%s, gender=%s, dob=%s, phone=%s, 
                email=%s, address=%s, hire_date=%s, department_id=%s, 
                designation=%s, basic_salary=%s 
                WHERE employee_id=%s
            """, (
                data['first_name'], data['last_name'], data['gender'], data['dob'],
                data['phone'], data['email'], data['address'], data['hire_date'],
                data['department_id'], data['designation'], data['basic_salary'],
                emp_id
            ))
            conn.commit()
            return jsonify({'success': True})
        elif request.method == 'DELETE':
            cursor.execute("DELETE FROM Employees WHERE employee_id=%s", (emp_id,))
            conn.commit()
            return jsonify({'success': True})
    finally:
        conn.close()

# --- Attendance API ---
@app.route('/api/attendance', methods=['GET', 'POST'])
def attendance_api():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor(dictionary=True)
        if request.method == 'GET':
            search = request.args.get('search', '').strip()
            query = """
                SELECT a.*, e.first_name, e.last_name 
                FROM Attendance a 
                JOIN Employees e ON a.employee_id = e.employee_id
            """
            params = []
            if search:
                query += " WHERE e.first_name LIKE %s OR e.last_name LIKE %s OR CONCAT(e.first_name, ' ', e.last_name) LIKE %s"
                params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])
            query += " ORDER BY a.attendance_id ASC"
            cursor.execute(query, params)
            attendance = cursor.fetchall()
            return jsonify(attendance)
        elif request.method == 'POST':
            data = request.json
            cursor.execute("""
                INSERT INTO Attendance (employee_id, attendance_date, status)
                VALUES (%s, %s, %s)
            """, (data['employee_id'], data['attendance_date'], data['status']))
            conn.commit()
            return jsonify({'success': True, 'id': cursor.lastrowid})
    finally:
        conn.close()

@app.route('/api/attendance/<int:att_id>', methods=['PUT', 'DELETE'])
def attendance_record_api(att_id):
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor()
        if request.method == 'PUT':
            data = request.json
            cursor.execute("""
                UPDATE Attendance SET employee_id=%s, attendance_date=%s, status=%s
                WHERE attendance_id=%s
            """, (data['employee_id'], data['attendance_date'], data['status'], att_id))
            conn.commit()
            return jsonify({'success': True})
        elif request.method == 'DELETE':
            cursor.execute("DELETE FROM Attendance WHERE attendance_id=%s", (att_id,))
            conn.commit()
            return jsonify({'success': True})
    finally:
        conn.close()

# --- Leaves API ---
@app.route('/api/leaves', methods=['GET', 'POST'])
def leaves_api():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor(dictionary=True)
        if request.method == 'GET':
            search = request.args.get('search', '').strip()
            query = """
                SELECT l.*, e.first_name, e.last_name 
                FROM Leaves l 
                JOIN Employees e ON l.employee_id = e.employee_id
            """
            params = []
            if search:
                query += " WHERE e.first_name LIKE %s OR e.last_name LIKE %s OR CONCAT(e.first_name, ' ', e.last_name) LIKE %s"
                params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])
            query += " ORDER BY l.leave_id ASC"
            cursor.execute(query, params)
            leaves = cursor.fetchall()
            return jsonify(leaves)
        elif request.method == 'POST':
            data = request.json
            cursor.execute("""
                INSERT INTO Leaves (employee_id, leave_type, start_date, end_date, status)
                VALUES (%s, %s, %s, %s, %s)
            """, (data['employee_id'], data['leave_type'], data['start_date'], data['end_date'], data['status']))
            conn.commit()
            return jsonify({'success': True, 'id': cursor.lastrowid})
    finally:
        conn.close()

@app.route('/api/leaves/<int:leave_id>', methods=['PUT', 'DELETE'])
def leave_api(leave_id):
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor()
        if request.method == 'PUT':
            data = request.json
            cursor.execute("""
                UPDATE Leaves SET employee_id=%s, leave_type=%s, start_date=%s, end_date=%s, status=%s
                WHERE leave_id=%s
            """, (data['employee_id'], data['leave_type'], data['start_date'], data['end_date'], data['status'], leave_id))
            conn.commit()
            return jsonify({'success': True})
        elif request.method == 'DELETE':
            cursor.execute("DELETE FROM Leaves WHERE leave_id=%s", (leave_id,))
            conn.commit()
            return jsonify({'success': True})
    finally:
        conn.close()

# --- Salary API ---
@app.route('/api/salary', methods=['GET', 'POST'])
def salary_api():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor(dictionary=True)
        if request.method == 'GET':
            search = request.args.get('search', '').strip()
            # Get latest salary per employee (or show all, but let's get one per employee for now)
            query = """
                SELECT s.*, e.first_name, e.last_name 
                FROM Salary s 
                JOIN Employees e ON s.employee_id = e.employee_id
            """
            params = []
            if search:
                query += " WHERE e.first_name LIKE %s OR e.last_name LIKE %s OR CONCAT(e.first_name, ' ', e.last_name) LIKE %s"
                params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])
            query += " ORDER BY s.salary_id ASC"
            cursor.execute(query, params)
            salaries = cursor.fetchall()
            return jsonify(salaries)
        elif request.method == 'POST':
            data = request.json
            net_salary = float(data['basic_salary']) + float(data['bonus']) - float(data['deduction'])
            try:
                cursor.execute("""
                    INSERT INTO Salary (employee_id, month, year, basic_salary, bonus, deduction, net_salary)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (
                    data['employee_id'], data['month'], data['year'],
                    data['basic_salary'], data['bonus'], data['deduction'], net_salary
                ))
                conn.commit()
                return jsonify({'success': True, 'id': cursor.lastrowid})
            except Error as e:
                if "Duplicate entry" in str(e):
                    # If duplicate, update instead of insert
                    cursor.execute("""
                        UPDATE Salary 
                        SET basic_salary = %s, bonus = %s, deduction = %s, net_salary = %s
                        WHERE employee_id = %s AND month = %s AND year = %s
                    """, (
                        data['basic_salary'], data['bonus'], data['deduction'], net_salary,
                        data['employee_id'], data['month'], data['year']
                    ))
                    conn.commit()
                    # Get the salary_id that was updated
                    cursor.execute("""
                        SELECT salary_id FROM Salary 
                        WHERE employee_id = %s AND month = %s AND year = %s
                    """, (data['employee_id'], data['month'], data['year']))
                    existing = cursor.fetchone()
                    return jsonify({'success': True, 'id': existing[0], 'message': 'Updated existing salary record'})
                else:
                    raise e
    finally:
        conn.close()

@app.route('/api/salary/<int:sal_id>', methods=['PUT', 'DELETE'])
def salary_record_api(sal_id):
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor()
        if request.method == 'PUT':
            data = request.json
            net_salary = float(data['basic_salary']) + float(data['bonus']) - float(data['deduction'])
            cursor.execute("""
                UPDATE Salary SET employee_id=%s, month=%s, year=%s, basic_salary=%s, bonus=%s, deduction=%s, net_salary=%s
                WHERE salary_id=%s
            """, (
                data['employee_id'], data['month'], data['year'],
                data['basic_salary'], data['bonus'], data['deduction'], net_salary, sal_id
            ))
            conn.commit()
            return jsonify({'success': True})
        elif request.method == 'DELETE':
            cursor.execute("DELETE FROM Salary WHERE salary_id=%s", (sal_id,))
            conn.commit()
            return jsonify({'success': True})
    finally:
        conn.close()

# --- Reports API ---
@app.route('/api/reports/employees/csv')
def export_employees_csv():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT e.*, d.department_name 
            FROM Employees e 
            JOIN Departments d ON e.department_id = d.department_id
        """)
        employees = cursor.fetchall()
        
        output = StringIO()
        if employees:
            writer = csv.DictWriter(output, fieldnames=employees[0].keys())
            writer.writeheader()
            writer.writerows(employees)
        else:
            output.write("No data available\n")
        
        output.seek(0)
        
        response = make_response(output.getvalue())
        response.headers["Content-Disposition"] = "attachment; filename=employees_report.csv"
        response.headers["Content-type"] = "text/csv"
        return response
    finally:
        conn.close()

@app.route('/api/reports/salary/csv')
def export_salary_csv():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.*, e.first_name, e.last_name 
            FROM Salary s 
            JOIN Employees e ON s.employee_id = e.employee_id
        """)
        salaries = cursor.fetchall()
        
        output = StringIO()
        if salaries:
            writer = csv.DictWriter(output, fieldnames=salaries[0].keys())
            writer.writeheader()
            writer.writerows(salaries)
        else:
            output.write("No data available\n")
        
        output.seek(0)
        
        response = make_response(output.getvalue())
        response.headers["Content-Disposition"] = "attachment; filename=salary_report.csv"
        response.headers["Content-type"] = "text/csv"
        return response
    finally:
        conn.close()

if __name__ == '__main__':
    app.run(debug=True)

