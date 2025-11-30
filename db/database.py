"""
Database connection and operations for SQLite
"""
import sqlite3
import os
from typing import Optional, List, Dict
from datetime import datetime
from db.models import Customer, Booking

DB_PATH = os.path.join(os.path.dirname(__file__), "bookings.db")

def get_db_connection():
    """Get SQLite database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Initialize database tables with enhanced schema"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create customers table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create bookings table with enhanced fields
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            booking_type TEXT NOT NULL,
            date TEXT,
            time TEXT,
            start_date TEXT,
            end_date TEXT,
            duration TEXT,
            start_time TEXT,
            end_time TEXT,
            status TEXT DEFAULT 'confirmed',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
    """)
    
    # Migrate existing database if needed
    migrate_database(conn)
    
    conn.commit()
    conn.close()

def migrate_database(conn):
    """Migrate existing database to add new fields"""
    cursor = conn.cursor()
    
    try:
        # Check if new columns exist
        cursor.execute("PRAGMA table_info(bookings)")
        columns = [column[1] for column in cursor.fetchall()]
        
        # Add new columns if they don't exist
        if 'start_date' not in columns:
            cursor.execute("ALTER TABLE bookings ADD COLUMN start_date TEXT")
        if 'end_date' not in columns:
            cursor.execute("ALTER TABLE bookings ADD COLUMN end_date TEXT")
        if 'duration' not in columns:
            cursor.execute("ALTER TABLE bookings ADD COLUMN duration TEXT")
        if 'start_time' not in columns:
            cursor.execute("ALTER TABLE bookings ADD COLUMN start_time TEXT")
        if 'end_time' not in columns:
            cursor.execute("ALTER TABLE bookings ADD COLUMN end_time TEXT")
        
        # Migrate existing data (copy date to start_date, time to start_time)
        cursor.execute("""
            UPDATE bookings 
            SET start_date = date, start_time = time 
            WHERE start_date IS NULL AND date IS NOT NULL
        """)
        
        conn.commit()
    except Exception as e:
        print(f"Migration note: {str(e)}")
        # Continue even if migration fails (table might already be updated)

def create_customer(name: str, email: str, phone: str) -> int:
    """Create a new customer and return customer_id"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO customers (name, email, phone)
        VALUES (?, ?, ?)
    """, (name, email, phone))
    
    customer_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return customer_id

def get_customer_by_email(email: str) -> Optional[Dict]:
    """Get customer by email"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM customers WHERE email = ?", (email,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return None

def create_booking(customer_id: int, booking_type: str, 
                  start_date: str = "", end_date: str = "", duration: str = "",
                  start_time: str = "", end_time: str = "",
                  date: str = "", time: str = "",  # Keep for backward compatibility
                  status: str = "confirmed") -> int:
    """Create a new booking and return booking ID (enhanced version)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Use new fields if provided, otherwise fall back to old fields
    if not start_date and date:
        start_date = date
    if not start_time and time:
        start_time = time
    
    cursor.execute("""
        INSERT INTO bookings (customer_id, booking_type, 
                            start_date, end_date, duration,
                            start_time, end_time,
                            date, time, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (customer_id, booking_type, 
          start_date, end_date, duration,
          start_time, end_time,
          start_date, start_time, status))  # Also populate old fields for compatibility
    
    booking_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return booking_id

def get_all_bookings() -> List[Dict]:
    """Get all bookings with customer information"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT 
            b.id,
            b.booking_type,
            b.date,
            b.time,
            b.status,
            b.created_at,
            c.customer_id,
            c.name,
            c.email,
            c.phone
        FROM bookings b
        JOIN customers c ON b.customer_id = c.customer_id
        ORDER BY b.created_at DESC
    """)
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_booking_by_id(booking_id: int) -> Optional[Dict]:
    """Get booking by ID with customer information"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT 
            b.id,
            b.booking_type,
            b.date,
            b.time,
            b.status,
            b.created_at,
            c.customer_id,
            c.name,
            c.email,
            c.phone
        FROM bookings b
        JOIN customers c ON b.customer_id = c.customer_id
        WHERE b.id = ?
    """, (booking_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return None

def search_bookings(search_term: str = "") -> List[Dict]:
    """Search bookings by name, email, phone, or booking type"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT 
            b.id,
            b.booking_type,
            b.date,
            b.time,
            b.status,
            b.created_at,
            c.customer_id,
            c.name,
            c.email,
            c.phone
        FROM bookings b
        JOIN customers c ON b.customer_id = c.customer_id
    """
    
    if search_term:
        query += """
            WHERE c.name LIKE ? 
            OR c.email LIKE ? 
            OR c.phone LIKE ?
            OR b.booking_type LIKE ?
        """
        search_pattern = f"%{search_term}%"
        params = [search_pattern, search_pattern, search_pattern, search_pattern]
    else:
        params = []
    
    query += " ORDER BY b.created_at DESC"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

