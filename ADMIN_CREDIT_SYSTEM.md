# Admin and Credit System Documentation

## Overview
This document describes the admin panel and credit system implemented in the GT Document Generator application.

## Credit System

### How it Works
- **Initial Credits**: Each new user receives 100 credits upon registration
- **Credit Cost**: Each document generation (BRD, SRS, FRS, Flowchart, Wireframe) costs 10 credits
- **Credit Validation**: Users cannot generate documents if they have less than 10 credits
- **Credit Display**: Current credit balance is shown in the header of the home page

### Credit Management
- Credits are automatically deducted after successful document generation
- If a user doesn't have enough credits, they see an error message with their current balance
- Only admins can add credits to user accounts

## Admin System

### Admin Features
1. **User Management Dashboard**: View all users, their credits, admin status, and registration date
2. **Credit Management**: Add credits to any user account
3. **Admin Promotion**: Promote regular users to admin status
4. **System Information**: View total users, admin count, and system statistics

### Admin Access
- Only users with admin privileges can access the admin dashboard
- Admin status is stored in the database (`is_admin` field)
- Admin users see an "Admin" button in the navigation header

### Making a User Admin
To make a user an admin, you can:

1. **Using the Admin Script** (Recommended):
   ```bash
   python make_admin.py user@example.com
   ```

2. **Direct Database Access**:
   ```sql
   UPDATE users SET is_admin = 1 WHERE email = 'user@example.com';
   ```

3. **Through Admin Dashboard**: (If you're already an admin)
   - Go to `/admin`
   - Find the user in the table
   - Click "Make Admin" button

## Database Schema

### Updated Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    credits INTEGER DEFAULT 100,
    is_admin INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### New Fields
- `credits`: Integer field storing user's credit balance (default: 100)
- `is_admin`: Integer field indicating admin status (0 = regular user, 1 = admin)
- `created_at`: Timestamp of user registration

## API Endpoints

### Admin Routes
- `GET /admin` - Admin dashboard (requires admin privileges)
- `POST /admin/add_credits` - Add credits to a user
- `POST /admin/make_admin` - Promote user to admin

### Credit Management Functions
- `get_user_credits(email)` - Get user's current credit balance
- `deduct_credits(email, amount)` - Deduct credits from user account
- `add_credits(email, amount)` - Add credits to user account
- `is_admin(email)` - Check if user has admin privileges

## Usage Examples

### For Regular Users
1. Register for a new account (receives 100 credits)
2. Generate documents (costs 10 credits each)
3. View credit balance in header
4. Contact admin when credits run low

### For Admins
1. Access admin dashboard at `/admin`
2. View all users and their credit balances
3. Add credits to user accounts as needed
4. Promote users to admin status
5. Monitor system usage and statistics

## Security Features
- Admin routes are protected with privilege checks
- Credit validation prevents unauthorized document generation
- Database transactions ensure credit operations are atomic
- User sessions are validated for all admin operations

## Error Handling
- Insufficient credits show clear error messages with current balance
- Admin access is denied with appropriate error messages
- Database errors are handled gracefully
- Credit operations are validated before execution

## Future Enhancements
- Credit purchase system
- Credit usage analytics
- Bulk credit operations
- Credit expiration system
- Advanced admin reporting
