import pyodbc
import bcrypt

# Connect to your DB — update with your details
conn = pyodbc.connect("DRIVER={SQL Server};SERVER=YOUR_SERVER;DATABASE=YOUR_DB;UID=YOUR_USER;PWD=YOUR_PASS")
cursor = conn.cursor()

# Get all users and their roles
cursor.execute("SELECT Username, Role FROM UserAccounts")
users = cursor.fetchall()

# Update each user's password based on their role
for username, role in users:
    if role == 'Admin':
        plain_password = 'admin123'
    elif role == 'Employee':
        plain_password = 'emp123'
    elif role == 'HR':
        plain_password = 'hr123'
    else:
        plain_password = 'user123'  # fallback default

    hashed_pw = bcrypt.hashpw(plain_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    cursor.execute("""
        UPDATE UserAccounts
        SET HashedPassword = ?
        WHERE Username = ?
    """, hashed_pw, username)

conn.commit()
conn.close()

print("✅ All user passwords updated successfully.")
