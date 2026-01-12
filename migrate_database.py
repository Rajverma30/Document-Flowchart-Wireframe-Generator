#!/usr/bin/env python3
"""
Database migration script to add missing columns to existing database.
Run this script to update the database schema.
"""

import sqlite3
import os
from werkzeug.security import generate_password_hash

def migrate_database():
    """Add missing columns to the users table"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    
    try:
        # Check if columns exist
        c.execute("PRAGMA table_info(users)")
        columns = [column[1] for column in c.fetchall()]
        
        # Add credits column if it doesn't exist
        if 'credits' not in columns:
            print("Adding 'credits' column...")
            c.execute("ALTER TABLE users ADD COLUMN credits INTEGER DEFAULT 100")
            print("✅ Added 'credits' column")
        else:
            print("✅ 'credits' column already exists")
        
        # Add is_admin column if it doesn't exist
        if 'is_admin' not in columns:
            print("Adding 'is_admin' column...")
            c.execute("ALTER TABLE users ADD COLUMN is_admin INTEGER DEFAULT 0")
            print("✅ Added 'is_admin' column")
        else:
            print("✅ 'is_admin' column already exists")
        
        # Add created_at column if it doesn't exist
        if 'created_at' not in columns:
            print("Adding 'created_at' column...")
            c.execute("ALTER TABLE users ADD COLUMN created_at TIMESTAMP")
            print("✅ Added 'created_at' column")
        else:
            print("✅ 'created_at' column already exists")
        
        # Update existing users to have 100 credits if they don't have any
        c.execute("UPDATE users SET credits = 100 WHERE credits IS NULL")
        
        conn.commit()
        print("✅ Database migration completed successfully!")
        
    except Exception as e:
        print(f"❌ Error during migration: {e}")
        return False
    finally:
        conn.close()
    
    return True

def create_admin_user():
    """Create the admin user"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    
    try:
        # Check if admin user already exists
        c.execute("SELECT * FROM users WHERE email = ?", ("vermaraj01110@gmail.com",))
        if c.fetchone():
            print("Admin user already exists, updating...")
            # Update existing user to be admin
            c.execute("UPDATE users SET is_admin = 1, credits = 100 WHERE email = ?", ("vermaraj01110@gmail.com",))
        else:
            print("Creating new admin user...")
            # Create new admin user
            password_hash = generate_password_hash("Shruti@18")
            c.execute("INSERT INTO users (email, password, credits, is_admin) VALUES (?, ?, ?, ?)", 
                     ("vermaraj01110@gmail.com", password_hash, 100, 1))
        
        conn.commit()
        print("✅ Admin user created/updated successfully!")
        print("📧 Email: vermaraj01110@gmail.com")
        print("🔑 Password: Shruti@18")
        print("👑 Admin Status: Yes")
        print("💳 Credits: 100")
        
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        return False
    finally:
        conn.close()
    
    return True

if __name__ == "__main__":
    print("🚀 Starting database migration...")
    
    if migrate_database():
        print("\n👨‍💼 Creating admin user...")
        if create_admin_user():
            print("\n🎉 Migration completed successfully!")
            print("\nYou can now login with:")
            print("📧 Email: vermaraj01110@gmail.com")
            print("🔑 Password: Shruti@18")
        else:
            print("\n❌ Failed to create admin user")
    else:
        print("\n❌ Database migration failed")
