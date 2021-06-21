import os

import dotenv
import sqlalchemy as sa
from sqlalchemy import orm

dotenv.load_dotenv()

if url := os.environ.get("DATABASE_URL"):
    os.environ["DATABASE_URL"] = url.replace("postgres://", "postgresql://")

engine = sa.create_engine(os.environ["DATABASE_URL"])
Session = orm.sessionmaker(bind=engine)
