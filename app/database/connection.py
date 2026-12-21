from sqlalchemy import create_engine, text
from app.config.settings import DATABASE_URL

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

def test_connection():
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            print("DATABASE connected successfully!")
            print("Result: ", result.scalar())

    except Exception as e:
        print("Database connection failed!")
        print(e)