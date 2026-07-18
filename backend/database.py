from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

import os

# SQLite database URL. In production, this can be changed to a MySQL connection string:
# SQLALCHEMY_DATABASE_URL = "mysql+pymysql://user:password@host/dbname"
db_path = os.environ.get("SQLITE_DB_PATH", "./smartpath.db")
if not db_path.startswith("sqlite://") and not db_path.startswith("mysql://"):
    SQLALCHEMY_DATABASE_URL = f"sqlite:///{db_path}"
else:
    SQLALCHEMY_DATABASE_URL = db_path

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
