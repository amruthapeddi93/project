from database import engine

try:
    with engine.connect() as connection:
        print("PostgreSQL connected successfully!")

except Exception as e:  # noqa: BLE001
    print("Connection failed:", e)
