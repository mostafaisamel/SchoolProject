import pyodbc

def get_connection():
    try:
        server = 'hossam-pc'  # The name of the remote SQL Server machine
        database = 'WindroseSetupFinal888'
        
        username = 'sa'
        password = 'P@ssw0rd'

        conn_str = f"""
            DRIVER={{ODBC Driver 17 for SQL Server}};
            SERVER={server};
            DATABASE={database};
            UID={username};
            PWD={password};
            """

        conn = pyodbc.connect(conn_str)
        print("✅ Connection successful.")
        return conn

    except Exception as e:
        print("❌ Connection failed.")
        print(e)
        return None

# Optional: run directly to test
if __name__ == "__main__":
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        try:
            print("📋 Listing all base tables in the database:\n")
            cursor.execute("""
                SELECT TABLE_SCHEMA, TABLE_NAME 
                FROM INFORMATION_SCHEMA.TABLES 
                WHERE TABLE_TYPE = 'BASE TABLE'
            """)
            for row in cursor.fetchall():
                print(f"{row.TABLE_SCHEMA}.{row.TABLE_NAME}")
        except Exception as e:
            print("❌ Failed to list tables.")
            print(e)

