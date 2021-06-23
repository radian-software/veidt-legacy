# Veidt contributing guide

This page has technical information about how Veidt is set up, and how
you can make changes.

## Get the project set up locally

Install the required software:

* [Git](https://git-scm.com/)
* [Python 3](https://www.python.org/)
* [Poetry](https://python-poetry.org/)
* [PostgreSQL](https://www.postgresql.org/)

Clone the repo:

```sh
% git clone https://github.com/raxod502/veidt.git
% cd veidt
```

Install the Python dependencies, and start a new shell with the
dependencies available:

```sh
% poetry install
% poetry shell
```

Create a local Postgres database to use for testing:

```sh
% sudo -u postgres createdb veidt
% sudo -u postgres createuser veidt -P
```

Now, copy `.env.sample` to `.env` in the project root, and fill in the
missing values according to the instructions in the file.

At this point you are ready to go, and you can start the server as
follows:

```sh
% FLASK_APP=veidt.app FLASK_ENV=development flask run
```

You can also run the command-line scripts in [veidt/cli], e.g.:

```sh
% python -m veidt.cli.update_comic nimona
```

## Tech stack

* Tooling
    * Poetry
* Languages
    * Python (backend)
    * JavaScript (frontend)
* Server
    * Flask
    * Flask-Login
    * Flask-Talisman
    * Jinja (templating)
    * Gunicorn
* Web scraping
    * requests
    * BeautifulSoup
* Storage
    * AWS S3
    * PostgreSQL
* ORM
    * SQLAlchemy
    * Alembic
* Crypto
    * bcrypt
* Infrastructure
    * Heroku
    * Heroku Postgres
    * Heroku Scheduler
    * Dead Man's Snitch

## Deployment setup

We have a free-tier Heroku app configured with

* Heroku Scheduler (Free)
* Dead Man's Snitch (Free)
* Heroku Postgres (Hobby Basic)

Config vars are:

```
AWS_ACCESS_KEY_ID=redacted
AWS_REGION=us-west-1
AWS_SECRET_ACCESS_KEY=redacted
DATABASE_URL=postgres://redacted:redacted@@ec2-redacted.compute-1.amazonaws.com:5432/redacted
DEADMANSSNITCH_API_KEY=redacted
DEAD_MANS_SNITCH_WEBHOOK=https://nosnch.in/redacted
DISABLE_POETRY_CREATE_RUNTIME_FILE=1
FLASK_SECRET_KEY=redacted
S3_BUCKET=veidt
```

Buildpack URLs are:

```
1. https://github.com/moneymeets/python-poetry-buildpack.git
2. heroku/python
```

The `veidt` S3 bucket is set up in the AWS console per the
instructions earlier on this page. We also have an IAM user for Heroku
with the following policy attached:

```
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "VisualEditor0",
            "Effect": "Allow",
            "Action": [
                "s3:PutObject",
                "s3:GetObject",
                "s3:ListBucket",
                "s3:DeleteObject"
            ],
            "Resource": [
                "arn:aws:s3:::veidt",
                "arn:aws:s3:::veidt/*"
            ]
        }
    ]
}
```
