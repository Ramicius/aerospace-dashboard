#!/bin/sh
set -e

if [ -n "$FIREBASE_CREDENTIALS_JSON" ]; then
  echo "$FIREBASE_CREDENTIALS_JSON" > /tmp/firebase_credentials.json
  export FIREBASE_CREDENTIALS=/tmp/firebase_credentials.json
fi

alembic upgrade head
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
