CREATE TABLE Departments(
department_id INT AUTO_INCREMENT PRIMARY KEY,
department_name VARCHAR(50),
location VARCHAR(100)
);
select *from Departments;

CREATE TABLE Employees(
employee_id INT AUTO_INCREMENT PRIMARY KEY,
first_name VARCHAR(50),
last_name VARCHAR(50),
gender VARCHAR(10),
dob DATE,
phone VARCHAR(15),
email VARCHAR(100),
address VARCHAR(200),
hire_date DATE,
department_id INT,
designation VARCHAR(50),
basic_salary DECIMAL(10,2),
FOREIGN KEY(department_id)
REFERENCES Departments(department_id)
);
select *from Employees;

CREATE TABLE Attendance(
attendance_id INT AUTO_INCREMENT PRIMARY KEY,
employee_id INT,
attendance_date DATE,
status VARCHAR(20),
FOREIGN KEY(employee_id)
REFERENCES Employees(employee_id)
);
select *from Attendance;

CREATE TABLE Leaves(
leave_id INT AUTO_INCREMENT PRIMARY KEY,
employee_id INT,
leave_type VARCHAR(30),
start_date DATE,
end_date DATE,
status VARCHAR(20),
FOREIGN KEY(employee_id)
REFERENCES Employees(employee_id)
);
select *From Leaves;

CREATE TABLE Salary(
salary_id INT AUTO_INCREMENT PRIMARY KEY,
employee_id INT,
month VARCHAR(20),
year INT,
basic_salary DECIMAL(10,2),
bonus DECIMAL(10,2),
deduction DECIMAL(10,2),
net_salary DECIMAL(10,2),
FOREIGN KEY(employee_id)
REFERENCES Employees(employee_id)
);
select *from Salary;