import datetime
import os
from urllib.parse import urlparse
import uuid

import flask
import sendgrid.helpers.mail as sendgrid_mail

from veidt import sendgrid_client
from veidt.app import db


def send_verification_email(user):
    token = str(uuid.uuid4()).replace("-", "")
    if os.environ.get("SENDGRID_ENABLED"):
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
        user.updated_time_ms = now_ms
        user.sent_verification_email_time_ms = now_ms
        user.verification_email_token = token
        db.session.commit()
