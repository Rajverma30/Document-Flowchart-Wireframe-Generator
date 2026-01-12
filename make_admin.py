#!/usr/bin/env python3
"""
Script to make a user an admin.
Run this script to promote a user to admin status.
"""

import sqlite3
import sys

def make_user_admin(email):
    """Make a user an admin by email"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    
    try:
        # Check if user exists
        c.execute("SELECT email FROM users WHERE email = ?", (email,))
        if not c.fetchone():
            print(f"User with email '{email}' not found!")
            return False
        
        # Make user admin
        c.execute("UPDATE users SET is_admin = 1 WHERE email = ?", (email,))
        conn.commit()
        
        if c.rowcount > 0:
            print(f"Successfully made '{email}' an admin!")
            return True
        else:
            print(f"Failed to make '{email}' an admin!")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python make_admin.py <email>")
        print("Example: python make_admin.py admin@example.com")
        sys.exit(1)
    
    email = sys.argv[1]
    make_user_admin(email)
