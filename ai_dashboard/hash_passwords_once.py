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

def fetch_all_users():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT Username, HashedPassword FROM UserAccounts")
    rows = cursor.fetchall()
    conn.close()
    return rows

def update_hashed_password(username, hashed_password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE UserAccounts SET HashedPassword=? WHERE Username=?
    """, hashed_password, username)
    conn.commit()
    conn.close()

def hash_passwords():
    users = fetch_all_users()
    for username, plain_password in users:
        try:
            # Only hash if not already hashed (bcrypt hashes start with $2b$ or $2a$)
            if not str(plain_password).startswith("$2b$"):
                hashed = bcrypt.hashpw(plain_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                update_hashed_password(username, hashed)
                print(f"[✓] Updated password for {username}")
            else:
                print(f"[✓] Already hashed: {username}")
        except Exception as e:
            print(f"[✗] Error for {username}: {e}")

if __name__ == "__main__":
    hash_passwords()
