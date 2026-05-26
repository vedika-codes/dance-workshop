import psycopg2

try:
    conn = psycopg2.connect(
        host="localhost",
        database="dance_workshop",
        user="postgres",
        password="Vedika@112007"
    )
    print("Database connected successfully!")

    cur = conn.cursor()
    cur.execute("SELECT * FROM users;")
    print("Users data:", cur.fetchall())

    cur.close()
    conn.close()

except Exception as e:
    print("Error:", e)
