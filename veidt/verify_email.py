import datetime
import os
from urllib.parse import urlparse
import uuid

import flask
from pypika import PostgreSQLQuery as Query
import sendgrid.helpers.mail as sendgrid_mail

from veidt import sendgrid_client
import veidt.db as db
from veidt.models import User
from veidt.util import get_current_user


def send_verification_email():
    token = str(uuid.uuid4()).replace("-", "")
    if not os.environ.get("SENDGRID_ENABLED"):
        return
    with db.txn() as txn:
        if not (user := get_current_user(txn=txn)):
            return
        parsed = urlparse(flask.request.base_url)
        sendgrid_client.mail.send.post(
            request_body=sendgrid_mail.Mail(
                sendgrid_mail.Email(
                    email=os.environ["SENDGRID_FROM_ADDRESS"], name="Veidt"
                ),
                sendgrid_mail.To(user.email),
                "Please verify your email address for Veidt",
                sendgrid_mail.Content(
                    "text/plain",
                    f"""\
Please click on the following link to verify your email address on Veidt, the free and open-source webcomic aggregator:
{parsed.scheme}://{parsed.netloc}/verify/{token}

If you didn't create an account on Veidt recently, you may ignore this email.""",
                ),
            ).get()
        )
        now_ms = int(datetime.datetime.now().timestamp() * 1000)
        txn.execute(
            str(
                Query.update(User)
                .set(User.updated_time_ms, now_ms)
                .set(User.sent_verification_email_time_ms, now_ms)
                .set(User.verification_email_token, token)
                .where(User.id == user.id)
            )
        )
