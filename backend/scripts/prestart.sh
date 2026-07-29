#! /usr/bin/env bash

set -e
set -x

# Let the DB start
python app/prestart.py

# Run migrations
if [ $ENVIRONMENT == "staging" ] || [ $ENVIRONMENT == "production" ]; then
  alembic upgrade head
fi

# Create initial data in DB
python app/initial_data.py
