.PHONY: setup teardown test lint build status logs validate

setup:
\tdocker compose up -d --build

teardown:
\tdocker compose down -v

test:
\tpython -m pytest -q

lint:
\tpython -m compileall -q portal services tests

build:
\tdocker compose build

status:
\tdocker compose ps

logs:
\tdocker compose logs --tail=200

scan:
\tpython scripts/docs_check.py

deploy:
\tbash scripts/k3d-up.sh

validate:
\tpython -m compileall -q portal services tests
\tpython -m pytest -q
