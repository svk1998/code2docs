run:
	uvicorn src.main:app --reload
test:
	pytest -q
migrate:
	psql $$DATABASE_URL -f migrations/001_init.sql
