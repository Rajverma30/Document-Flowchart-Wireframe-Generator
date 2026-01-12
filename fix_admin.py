#!/usr/bin/env python3
"""
Script to fix admin user login issue
"""

import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

def fix_admin_user():
    """Fix admin user password"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    
    try:
        # Get current admin user
        c.execute("SELECT email, password FROM users WHERE email = ?", ("vermaraj01110@gmail.com",))
        result = c.fetchone()
        
        if result:
            print(f"Found admin user: {result[0]}")
            
            # Test current password
            current_hash = result[1]
            test_password = "Shruti@18"
            
            if check_password_hash(current_hash, test_password):
                print("✅ Password is correct!")
            else:
                print("❌ Password is incorrect, updating...")
                # Update password
                new_hash = generate_password_hash(test_password)
                c.execute("UPDATE users SET password = ? WHERE email = ?", (new_hash, "vermaraj01110@gmail.com"))
                conn.commit()
                print("✅ Password updated!")
                
                # Verify new password
                if check_password_hash(new_hash, test_password):
                    print("✅ New password verified!")
                else:
                    print("❌ Password verification failed!")
        else:
            print("❌ Admin user not found!")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    fix_admin_user()
