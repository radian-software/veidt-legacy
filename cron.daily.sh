#!/usr/bin/env bash

set -euo pipefail

exec python -m veidt.cli.cron.daily
