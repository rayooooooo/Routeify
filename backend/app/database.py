# create a new SQLAlchemy engine instance
from sqlalchemy import create_engine
# create a configured "Session" class
# create a base class for declarative class definitions
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import settings

# Database connection setup
engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Dependency to get a database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
