from sqlalchemy import create_engine,URL
from dotenv import load_dotenv
import os
from sqlalchemy.orm import sessionmaker

load_dotenv()

db_test_name = os.getenv('POSTGRES_TEST_DB')
db_test_username = os.getenv('POSTGRES_USER')
db_test_password = os.getenv('POSTGRES_PASSWORD')

if not all([db_test_name, db_test_username, db_test_password]):
    raise ValueError(
        "Test database configuration is incomplete. "
        "Check POSTGRES_TEST_DB, POSTGRES_USER and POSTGRES_PASSWORD."
    )


db_test_url = URL.create(
    drivername="postgresql+psycopg",
    username=db_test_username,
    password=db_test_password,
    host='localhost',
    port=5432,
    database=db_test_name
)



test_engine = create_engine(db_test_url)

test_session_factory = sessionmaker(bind=test_engine)

def override_get_db():
    test_db = test_session_factory()
    try:
        yield test_db
    finally:
        test_db.close()

