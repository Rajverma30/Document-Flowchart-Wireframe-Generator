#!/usr/bin/env python3
"""
Script to create credit_requests table
"""

import sqlite3

def create_credit_requests_table():
    """Create credit_requests table"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    
    try:
        c.execute('''CREATE TABLE IF NOT EXISTS credit_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            requested_credits INTEGER NOT NULL,
            payment_amount REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            payment_proof TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            approved_at TIMESTAMP,
            approved_by TEXT
        )''')
        
        conn.commit()
        print("✅ Credit requests table created successfully!")
        
    except Exception as e:
        print(f"❌ Error creating table: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    create_credit_requests_table()
