
import mysql.connector
from mysql.connector import Error
import tkinter as tk
from tkinter import messagebox

class Database:
    def __init__(self):
        self.host = 'localhost'
        self.port = 3306
        self.user = 'root'
        self.password = 'Vaishu@123'
        self.database = 'employee_management'
        self.connection = None
    
    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database
            )
            return self.connection
        except Error as e:
            messagebox.showerror("Database Connection Error", f"Failed to connect to database:\n{e}")
            print(f"Database connection error: {e}")
            return None
    
    def disconnect(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
    
    def execute_query(self, query, params=None):
        if not self.connection or not self.connection.is_connected():
            messagebox.showerror("Database Error", "Not connected to database!")
            return None
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())
            self.connection.commit()
            return cursor
        except Error as e:
            messagebox.showerror("Database Error", f"Query failed:\n{e}")
            print(f"Query execution error: {e}")
            if self.connection:
                self.connection.rollback()
            return None
    
    def fetch_all(self, query, params=None):
        if not self.connection or not self.connection.is_connected():
            messagebox.showerror("Database Error", "Not connected to database!")
            return None
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())
            return cursor.fetchall()
        except Error as e:
            messagebox.showerror("Database Error", f"Fetch failed:\n{e}")
            print(f"Fetch error: {e}")
            return None
    
    def fetch_one(self, query, params=None):
        if not self.connection or not self.connection.is_connected():
            messagebox.showerror("Database Error", "Not connected to database!")
            return None
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())
            return cursor.fetchone()
        except Error as e:
            messagebox.showerror("Database Error", f"Fetch failed:\n{e}")
            print(f"Fetch one error: {e}")
            return None
