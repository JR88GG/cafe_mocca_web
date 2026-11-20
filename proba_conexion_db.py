import psycopg2
from getpass import getpass
from sqlalchemy import create_engine, text, URL

password = getpass("Contraseña de PostgreSQL: ")

config = {
    "host": "127.0.0.1",
    "port": 5432,
    "dbname": "cafe_mocca",
    "user": "cafe_mocca_app",
    "password": password
}

# PRUEBA 1: Conexión directa
print("\n[1] Probando psycopg2...")

try:
    with psycopg2.connect(**config) as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT current_database()")
            print("CORRECTO:", cursor.fetchone())
except Exception as e:
    print("ERROR:", type(e).__name__, str(e))


# PRUEBA 2: SQLAlchemy con URL.create()
print("\n[2] Probando SQLAlchemy con URL...")

url = URL.create(
    "postgresql+psycopg2",
    username=config["user"],
    password=password,
    host=config["host"],
    port=config["port"],
    database=config["dbname"]
)

engine = create_engine(url)

try:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT current_database()"))
        print("CORRECTO:", result.fetchone())
except Exception as e:
    print("ERROR:", type(e).__name__, str(e))
finally:
    engine.dispose()


# PRUEBA 3: SQLAlchemy usando conexión directa
print("\n[3] Probando SQLAlchemy con creator...")

engine = create_engine(
    "postgresql+psycopg2://",
    creator=lambda: psycopg2.connect(**config)
)

try:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT current_database()"))
        print("CORRECTO:", result.fetchone())
except Exception as e:
    print("ERROR:", type(e).__name__, str(e))
finally:
    engine.dispose()
    