
import mysql.connector
from mysql.connector import Error

def delete_duplicate_salaries():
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
            cursor = conn.cursor()
            
            # Step 1: Add a UNIQUE constraint to prevent future duplicates (employee_id + month + year)
            try:
                cursor.execute("""
                    ALTER TABLE Salary
                    ADD CONSTRAINT unique_employee_month_year UNIQUE (employee_id, month, year)
                """)
                print("Added UNIQUE constraint to prevent future duplicate salaries!")
            except Error as e:
                if "Duplicate key name" in str(e) or "Duplicate entry" in str(e) or "Duplicate column name" in str(e):
                    print("Unique constraint may already exist or there are existing duplicates - let's delete duplicates first!")
                else:
                    raise e
            
            # Step 2: Delete existing duplicates, keeping the one with the smallest salary_id
            cursor.execute("""
                DELETE s1 FROM Salary s1
                INNER JOIN Salary s2 
                ON s1.employee_id = s2.employee_id 
                AND s1.month = s2.month 
                AND s1.year = s2.year 
                AND s1.salary_id > s2.salary_id
            """)
            deleted_count = cursor.rowcount
            conn.commit()
            
            print(f"Deleted {deleted_count} duplicate salary records!")
            
    except Error as e:
        print(f"Error deleting duplicates: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()
            print("Connection closed!")

if __name__ == "__main__":
    delete_duplicate_salaries()
