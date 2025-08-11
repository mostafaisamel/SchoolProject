import pyodbc
import bcrypt

def get_connection():
    return pyodbc.connect("""
        DRIVER={ODBC Driver 17 for SQL Server};
        SERVER=hossam-pc;
        DATABASE=WindroseSetupFinal888;
        UID=sa;
        PWD=P@ssw0rd;
    """)

def insert_admin_users(admins):
    conn = get_connection()
    cursor = conn.cursor()

    for username, password in admins:
        hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        cursor.execute("""
            INSERT INTO UserAccounts (Username, HashedPassword, Role, EmployeeID)
            VALUES (?, ?, ?, NULL)
        """, username, hashed_pw, "Admin")

        print(f"[✓] Inserted Admin: {username} | Password: {password}")

    conn.commit()
    conn.close()

# Example usage:
admins = [
    ("Mostafa Ismael Abbas", "admin1"),
    ("Eng Mahmoud", "admin2"),
    ("Eng Hossam", "admin3"),
    ("Eng Ahmed", "admin4")
]

insert_admin_users(admins)
