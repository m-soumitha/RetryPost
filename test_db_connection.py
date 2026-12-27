import psycopg2
from getpass import getpass

try:
    conn = psycopg2.connect(
        host="127.0.0.1",
        port=5432,
        dbname="retrypost",
        user="postgres",
        password=getpass("PostgreSQL password: ")
    )

    print("PostgreSQL connection successful!")

    cur = conn.cursor()
    cur.execute("SELECT version();")
    print(cur.fetchone()[0])

    cur.close()
    conn.close()

except Exception as e:
    print("Connection failed:")
    print(e)