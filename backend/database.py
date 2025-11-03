# backend/database.py
import sqlite3
import datetime
from typing import Optional, List, Dict, Any

# Database configuration
DB_FILE = "campusops.db"

def get_db_connection():
    """Get database connection with row factory for easier access"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    """Create all database tables if they don't exist"""
    conn = get_db_connection()
    c = conn.cursor()

    # Users table
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY,
      username TEXT NOT NULL UNIQUE,
      role TEXT NOT NULL,
      email TEXT,
      full_name TEXT,
      department TEXT,
      created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )""")

    # Assets table
    c.execute("""
    CREATE TABLE IF NOT EXISTS assets (
      id INTEGER PRIMARY KEY,
      name TEXT NOT NULL,
      type TEXT NOT NULL,
      location TEXT NOT NULL,
      status TEXT NOT NULL,
      criticality TEXT NOT NULL,
      purchase_date TEXT,
      warranty_expiry TEXT,
      serial_number TEXT,
      created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )""")

    # Tickets table
    c.execute("""
    CREATE TABLE IF NOT EXISTS tickets (
      id INTEGER PRIMARY KEY,
      asset_id INTEGER NOT NULL,
      description TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'Open',
      priority TEXT NOT NULL DEFAULT 'Low',
      opened_at TEXT NOT NULL,
      closed_at TEXT,
      cost_estimate REAL DEFAULT 0.0,
      created_by_user_id INTEGER,
      assigned_to INTEGER,
      resolution_notes TEXT,
      created_at TEXT DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY(asset_id) REFERENCES assets(id),
      FOREIGN KEY(created_by_user_id) REFERENCES users(id),
      FOREIGN KEY(assigned_to) REFERENCES users(id)
    )""")

    # Approvals table
    c.execute("""
    CREATE TABLE IF NOT EXISTS approvals (
      id INTEGER PRIMARY KEY,
      ticket_id INTEGER NOT NULL,
      approver_user_id INTEGER NOT NULL,
      status TEXT NOT NULL DEFAULT 'Pending',
      decision_time TEXT,
      notes TEXT,
      created_at TEXT DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY(ticket_id) REFERENCES tickets(id),
      FOREIGN KEY(approver_user_id) REFERENCES users(id)
    )""")

    conn.commit()
    conn.close()

def seed_sample_data():
    """Seed database with realistic test data"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Clear existing data for clean seeding
    c.execute("DELETE FROM approvals")
    c.execute("DELETE FROM tickets")
    c.execute("DELETE FROM assets")
    c.execute("DELETE FROM users")
    
    # Reset autoincrement counters (only if sqlite_sequence exists)
    try:
        c.execute("DELETE FROM sqlite_sequence WHERE name IN ('users', 'assets', 'tickets', 'approvals')")
    except sqlite3.OperationalError:
        pass  # sqlite_sequence doesn't exist yet, ignore
    
    # Insert sample users
    users_data = [
        (1, "alice", "staff", "alice@university.edu", "Alice Johnson", "IT Support", "2024-01-15T09:00:00"),
        (2, "bob", "admin", "bob@university.edu", "Bob Smith", "IT Administration", "2024-01-10T08:30:00"),
        (3, "dora", "approver", "dora@university.edu", "Dora Chen", "Finance", "2024-01-08T10:15:00"),
        (4, "carlos", "staff", "carlos@university.edu", "Carlos Rodriguez", "IT Support", "2024-02-01T09:30:00"),
        (5, "emma", "admin", "emma@university.edu", "Emma Wilson", "IT Administration", "2024-01-20T11:00:00")
    ]
    
    c.executemany("""
        INSERT INTO users (id, username, role, email, full_name, department, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, users_data)
    
    # Insert sample assets
    assets_data = [
        (1, "Core Router DC1", "Router", "Data Center", "In Use", "Critical", "2023-01-15", "2026-01-15", "RTR-001", "2024-01-15T09:00:00"),
        (2, "Lab Laptop 3", "Laptop", "Computer Lab 3", "In Use", "Medium", "2023-06-20", "2026-06-20", "LAP-003", "2024-01-15T09:05:00"),
        (3, "Library Printer A", "Printer", "Main Library", "In Use", "Medium", "2023-03-10", "2026-03-10", "PRT-LIB-A", "2024-01-15T09:10:00"),
        (4, "WiFi AP Building B", "Access Point", "Academic Building B", "In Use", "High", "2023-05-25", "2027-05-25", "AP-BB-01", "2024-01-15T09:15:00"),
        (5, "Server VM Host 1", "Server", "Data Center", "In Use", "Critical", "2022-11-30", "2025-11-30", "SRV-VM-01", "2024-01-15T09:20:00"),
        (6, "Projector Room 101", "Projector", "Classroom 101", "In Use", "Low", "2023-08-15", "2026-08-15", "PRJ-101", "2024-01-15T09:25:00"),
        (7, "Switch Floor 2", "Switch", "Academic Building A Floor 2", "In Use", "High", "2023-04-12", "2027-04-12", "SW-A2-01", "2024-01-15T09:30:00"),
        (8, "Faculty Laptop 12", "Laptop", "Faculty Office 205", "In Use", "Medium", "2023-09-05", "2026-09-05", "FAC-LAP-12", "2024-01-15T09:35:00"),
        (9, "Backup Storage Unit", "Storage", "Data Center", "In Use", "High", "2023-02-28", "2026-02-28", "STG-BCK-01", "2024-01-15T09:40:00"),
        (10, "Conference Room TV", "Display", "Conference Room A", "In Use", "Low", "2023-07-18", "2026-07-18", "TV-CONF-A", "2024-01-15T09:45:00")
    ]
    
    c.executemany("""
        INSERT INTO assets (id, name, type, location, status, criticality, purchase_date, warranty_expiry, serial_number, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, assets_data)
    
    # Insert sample tickets with realistic timestamps
    base_time = datetime.datetime.now()
    tickets_data = [
        (1, 1, "Core router experiencing intermittent connectivity issues", "Open", "Critical", 
         (base_time - datetime.timedelta(hours=50)).isoformat(), None, 250.0, 1, 2, None),
        (2, 2, "Laptop screen flickering, needs replacement", "Pending Approval", "High", 
         (base_time - datetime.timedelta(hours=5)).isoformat(), None, 300.0, 1, None, None),
        (3, 3, "Printer not responding to print jobs", "In Progress", "Medium", 
         (base_time - datetime.timedelta(hours=24)).isoformat(), None, 150.0, 4, 1, None),
        (4, 4, "WiFi access point losing signal frequently", "Open", "High", 
         (base_time - datetime.timedelta(hours=12)).isoformat(), None, 200.0, 1, 2, None),
        (5, 5, "Server running at high CPU utilization", "Open", "Critical", 
         (base_time - datetime.timedelta(hours=8)).isoformat(), None, 500.0, 2, 5, None),
        (6, 6, "Projector bulb needs replacement", "Resolved", "Low", 
         (base_time - datetime.timedelta(hours=72)).isoformat(), 
         (base_time - datetime.timedelta(hours=48)).isoformat(), 80.0, 4, 1, "Replaced projector bulb"),
        (7, 7, "Network switch port malfunction", "In Progress", "Medium", 
         (base_time - datetime.timedelta(hours=18)).isoformat(), None, 175.0, 1, 2, None),
        (8, 8, "Faculty laptop running very slowly", "Open", "Low", 
         (base_time - datetime.timedelta(hours=6)).isoformat(), None, 0.0, 4, None, None),
        (9, 9, "Backup storage showing disk errors", "Open", "High", 
         (base_time - datetime.timedelta(hours=36)).isoformat(), None, 800.0, 2, 5, None),
        (10, 10, "Conference room TV no signal issue", "Resolved", "Low", 
         (base_time - datetime.timedelta(hours=96)).isoformat(), 
         (base_time - datetime.timedelta(hours=72)).isoformat(), 0.0, 4, 1, "Replaced HDMI cable"),
        (11, 1, "Router firmware update required", "Open", "Medium", 
         (base_time - datetime.timedelta(hours=2)).isoformat(), None, 0.0, 2, 2, None),
        (12, 7, "Switch needs port configuration update", "Resolved", "Low", 
         (base_time - datetime.timedelta(hours=120)).isoformat(), 
         (base_time - datetime.timedelta(hours=96)).isoformat(), 0.0, 2, 2, "Updated port configuration"),
        (13, 3, "Library printer paper jam clearing", "Resolved", "Low", 
         (base_time - datetime.timedelta(hours=168)).isoformat(), 
         (base_time - datetime.timedelta(hours=166)).isoformat(), 0.0, 1, 1, "Cleared paper jam and cleaned rollers"),
        (14, 5, "Server memory upgrade needed", "Open", "Medium", 
         (base_time - datetime.timedelta(hours=4)).isoformat(), None, 1200.0, 5, 5, None),
        (15, 8, "Faculty laptop keyboard replacement", "Pending Approval", "Medium", 
         (base_time - datetime.timedelta(hours=1)).isoformat(), None, 125.0, 4, None, None)
    ]
    
    c.executemany("""
        INSERT INTO tickets (id, asset_id, description, status, priority, opened_at, closed_at, cost_estimate, created_by_user_id, assigned_to, resolution_notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, tickets_data)
    
    # Insert sample approvals
    approvals_data = [
        (1, 2, 3, "Pending", None, "High-cost repair needs budget approval"),
        (2, 15, 3, "Pending", None, "Standard hardware replacement"),
        (3, 6, 3, "Approved", (base_time - datetime.timedelta(hours=49)).isoformat(), "Approved for routine maintenance"),
        (4, 10, 3, "Approved", (base_time - datetime.timedelta(hours=73)).isoformat(), "Low cost, approved"),
        (5, 12, 3, "Approved", (base_time - datetime.timedelta(hours=97)).isoformat(), "Configuration change approved"),
        (6, 13, 3, "Approved", (base_time - datetime.timedelta(hours=167)).isoformat(), "Routine maintenance approved"),
        (7, 9, 3, "Pending", None, "Critical infrastructure repair - urgent review needed"),
        (8, 14, 3, "Pending", None, "Hardware upgrade requires budget review")
    ]
    
    c.executemany("""
        INSERT INTO approvals (id, ticket_id, approver_user_id, status, decision_time, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    """, approvals_data)
    
    conn.commit()
    conn.close()
    
    return {"message": "Sample data seeded successfully", "users": len(users_data), "assets": len(assets_data), "tickets": len(tickets_data), "approvals": len(approvals_data)}

def init_database():
    """Initialize database with tables and optionally seed data"""
    create_tables()
    return {"message": "Database initialized successfully"}