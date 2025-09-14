from sqlmodel import create_engine

DATABASE_URL = "sqlite:///./synesthesia.db"  # or your Postgres/MySQL URL
engine = create_engine(DATABASE_URL, echo=True)
