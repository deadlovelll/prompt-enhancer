test:
	docker compose --profile app-test run --rm --build app-test

test-local:
	@set -a && \
	source ../.env.test && \
	set +a && \
	PYTHONPATH=. pytest -v --tb=short --disable-warnings --cov=. --cov-fail-under=99