import pyodbc
import bcrypt
import secrets
import string

# --- DB CONNECTION ---
def get_connection():
    return pyodbc.connect(
        r"DRIVER={ODBC Driver 17 for SQL Server};"
        r"SERVER=hossam-pc;"
        r"DATABASE=WindroseSetupFinal888;"
        r"UID=sa;"
        r"PWD=P@ssw0rd;"
    )

# --- PASSWORD GENERATION ---
def generate_password(length=10):
    characters = string.ascii_letters + string.digits
    return ''.join(secrets.choice(characters) for _ in range(length))

# --- TABLE CREATION ---
def create_user_table_if_not_exists(cursor):
    cursor.execute("""
        IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'UserAccounts')
        CREATE TABLE UserAccounts (
            ID INT IDENTITY(1,1) PRIMARY KEY,
            Username NVARCHAR(350) UNIQUE NOT NULL,
            HashedPassword NVARCHAR(255) NOT NULL,
            Role NVARCHAR(50) NOT NULL DEFAULT 'Employee',
            EmployeeID INT NULL
        )
    """)

# --- MAIN SYNC ---
def sync_users():
    conn = get_connection()
    cursor = conn.cursor()

    create_user_table_if_not_exists(cursor)

    cursor.execute("SELECT ID, ArName FROM Employees")
    employees = cursor.fetchall()

    for emp_id, ar_name in employees:
        # Check if user already exists
        cursor.execute("SELECT COUNT(*) FROM UserAccounts WHERE Username = ?", (ar_name,))
        if cursor.fetchone()[0] == 0:
            # Generate password and hash
            raw_password = generate_password()
            hashed_pw = bcrypt.hashpw(raw_password.encode(), bcrypt.gensalt()).decode()

            # Insert new user
            cursor.execute("""
                INSERT INTO UserAccounts (Username, HashedPassword, Role, EmployeeID)
                VALUES (?, ?, ?, ?)
            """, (ar_name, hashed_pw, "Employee", emp_id))

            print(f"[✓] Synced user: {ar_name} | Password: {raw_password}")

    conn.commit()
    conn.close()
    print("✅ Sync complete.")

if __name__ == "__main__":
    sync_users()
