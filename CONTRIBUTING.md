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
% sudo -u postgres createuser "$USER" -P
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

## Adding a new webcomic

Create a new file in [`veidt/comics`](veidt/comics) named like
`full_name_of_your_webcomic.py`. Start with the following required
template:

```
from veidt import scraper

FIRST_PAGE = "hyperlink to first page"
NAME = "Full Name of Your Webcomic"
AUTHOR = "Author Authorson"  # can be a list

class ScrapedPage(scraper.ScrapedPage):
    def get_previous_page_url(self):
        raise NotImplementedError

    def get_next_page_url(self):
        raise NotImplementedError

    def get_content_url(self):
        raise NotImplementedError
```

Also fill in as many optional variables as are appropriate:

```
DONATE = "hyperlink to donate to support the webcomic"  # can be a list
BUY = "hyperlink to buy print copies of webcomic"  # can be a list
COMPLETED = True  # if the webcomic is permanently done
NO_HOTLINK = True  # if hotlinking won't work
```

Now take a read through the `ScrapedPage` method docstrings in
[`veidt/scraper.py`](veidt/scraper.py), and implement all the methods
that can be implemented for your webcomic.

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
* Messaging
    * SendGrid
* Storage
    * AWS S3
    * PostgreSQL
* Query
    * PyPika
    * Psycopg
    * Alembic
* Crypto
    * bcrypt
* Hosting
    * Heroku
    * Heroku Postgres
    * Heroku Scheduler
* DNS
    * Namecheap
    * Cloudflare
* Monitoring
    * Dead Man's Snitch
    * Sentry
* Metrics
    * Fathom Analytics

## Deployment setup

We have a free-tier Heroku app configured with

* Heroku Scheduler (Free)
* Dead Man's Snitch (Free)
* Heroku Postgres (Hobby Basic)

Config vars are:

```
ALT_DOMAINS=www.veidt.enterprises,veidt.herokuapp.com
AWS_ACCESS_KEY_ID=redacted
AWS_REGION=us-west-1
AWS_SECRET_ACCESS_KEY=redacted
CANONICAL_DOMAIN=veidt.enterprises
DATABASE_URL=postgres://redacted:redacted@ec2-redacted.compute-1.amazonaws.com:5432/redacted
DEADMANSSNITCH_API_KEY=redacted
DEAD_MANS_SNITCH_WEBHOOK=https://nosnch.in/redacted
DISABLE_POETRY_CREATE_RUNTIME_FILE=1
FLASK_SECRET_KEY=redacted
S3_BUCKET=veidt
SENDGRID_API_KEY=redacted
SENDGRID_ENABLED=1
SENDGRID_FROM_ADDRESS=veidt@intuitiveexplanations.com
SENTRY_DSN=https://redacted@redacted.ingest.sentry.io/redacted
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

## Cost

Veidt was designed with low hosting costs in mind. Here is the
approximately monthly bill:

* $9 for Heroku Postgres (Hobby Dev)
* $2.51 for `veidt.enterprises` domain on Namecheap
* $0.023/GB for AWS S3 (currently 3 GB)
