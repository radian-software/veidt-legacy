import logging
import os

import dotenv
import pyhibp
import sendgrid
import sentry_sdk
import sentry_sdk.integrations.flask as sentry_flask
import sqlalchemy as sa
from sqlalchemy import orm

logging.basicConfig(level=logging.INFO)

dotenv.load_dotenv()

if url := os.environ.get("DATABASE_URL"):
    os.environ["DATABASE_URL"] = url.replace("postgres://", "postgresql://")

engine = sa.create_engine(os.environ["DATABASE_URL"])
Session = orm.sessionmaker(bind=engine)

pyhibp.set_user_agent("Veidt/1.0 (+https://github.com/raxod502/veidt)")

# This doesn't throw an error, even if the API key is unset.
sendgrid_client = sendgrid.SendGridAPIClient(
    api_key=os.environ.get("SENDGRID_API_KEY")
).client


if dsn := os.environ.get("SENTRY_DSN"):
    sentry_sdk.init(
        dsn=dsn,
        integrations=[sentry_flask.FlaskIntegration()],
        traces_sample_rate=0.0,
    )
