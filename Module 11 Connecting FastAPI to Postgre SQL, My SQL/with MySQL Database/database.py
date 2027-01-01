from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# Database URL
SQLALCHEMY_DATABASE_URL = (
    "mysql+pymysql://root:1234@localhost:3306/todoapplicationdatabase"
)

# Create Engine
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# Create Session
SessionLocal = sessionmaker(autoflush=False, bind=engine)

# Create Base
Base = declarative_base()
