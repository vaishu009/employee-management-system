
import mysql.connector
from mysql.connector import Error
from datetime import date
from decimal import Decimal
import random

def insert_default_data():
    try:
        # Connect to DB (same credentials as app.py)
        conn = mysql.connector.connect(
            host='localhost',
            port=3306,
            user='root',
            password='Vaishu@123',
            database='employee_management'
        )
        
        if conn.is_connected():
            cursor = conn.cursor(dictionary=True)
            
            # Step 1: Get first 25 employees (ordered by employee_id)
            cursor.execute("SELECT * FROM Employees ORDER BY employee_id ASC LIMIT 25")
            employees = cursor.fetchall()
            if not employees:
                print("No employees found in database!")
                return
            
            # Step 2: Define dates for last 2 months (May and June 2024)
            months = ['May', 'June']
            years = [2024, 2024]
            
            for emp in employees:
                emp_id = emp['employee_id']
                basic_salary = emp['basic_salary']
                
                # --- Insert Salary data ---
                for month, year in zip(months, years):
                    bonus = basic_salary * Decimal('0.1')  # 10% bonus
                    bonus = round(bonus, 2)
                    deduction = basic_salary * Decimal('0.05')  # 5% deduction
                    deduction = round(deduction, 2)
                    net_salary = basic_salary + bonus - deduction
                    
                    cursor.execute("""
                        INSERT INTO Salary (employee_id, month, year, basic_salary, bonus, deduction, net_salary)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, (emp_id, month, year, basic_salary, bonus, deduction, net_salary))
                
                # --- Insert Attendance data (10 days per month) ---
                attendance_statuses = ['Present', 'Present', 'Present', 'Absent', 'Half Day']
                
                # May 2024: 10 random days
                for day in range(1, 11):
                    att_date = date(2024, 5, day)
                    status = random.choice(attendance_statuses)
                    cursor.execute("""
                        INSERT INTO Attendance (employee_id, attendance_date, status)
                        VALUES (%s, %s, %s)
                    """, (emp_id, att_date, status))
                
                # June 2024: 10 random days
                for day in range(1, 11):
                    att_date = date(2024, 6, day)
                    status = random.choice(attendance_statuses)
                    cursor.execute("""
                        INSERT INTO Attendance (employee_id, attendance_date, status)
                        VALUES (%s, %s, %s)
                    """, (emp_id, att_date, status))
                
                # --- Insert Leave data (1 leave per employee) ---
                leave_types = ['Casual', 'Sick', 'Earned']
                leave_type = random.choice(leave_types)
                leave_start = date(2024, 5, 15)
                leave_end = date(2024, 5, 16)
                leave_status = 'Approved'
                
                cursor.execute("""
                    INSERT INTO Leaves (employee_id, leave_type, start_date, end_date, status)
                    VALUES (%s, %s, %s, %s, %s)
                """, (emp_id, leave_type, leave_start, leave_end, leave_status))
            
            conn.commit()
            print("Default data inserted successfully!")
            print(f"- Salary entries for {len(employees)} employees x 2 months")
            print(f"- Attendance entries for {len(employees)} employees x 20 days")
            print(f"- Leave entries for {len(employees)} employees")
            
    except Error as e:
        print(f"Error inserting data: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()
            print("Connection closed!")

if __name__ == "__main__":
    insert_default_data()
