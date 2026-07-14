
# Employee Payroll Management System

A desktop application built with Python, Tkinter, and MySQL for managing employee payroll.

## Features

- **Login System**: Default credentials (username: admin, password: admin123)
- **Dashboard**: Overview with statistics
- **Employee Management**: CRUD operations for employees
- **Attendance Management**: Track employee attendance
- **Leave Management**: Manage employee leaves
- **Salary Management**: Calculate and manage salaries
- **Reports**: Generate and export reports (CSV)

## Installation

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Set up MySQL database:
   - Create database named `payroll_system`
   - Execute `Tables.sql` to create tables
   - Update database credentials in `db.py`

3. Run the application:
   ```
   python main.py
   ```

## Default Credentials

- Username: root
- Password: Vaishu@123

## Project Structure

```
Payroll_System/
├── main.py          # Main entry point
├── db.py            # Database connection
├── login.py         # Login window
├── dashboard.py     # Dashboard window
├── employee.py      # Employee management
├── attendance.py    # Attendance management
├── leave.py         # Leave management
├── salary.py        # Salary management
├── reports.py       # Reports generation
├── requirements.txt # Dependencies
├── Tables.sql       # Database schema
└── README.md        # This file
```
