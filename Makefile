.PHONY: run test

run:
	PYTHONPATH=src python -m mm.bench

test:
	PYTHONPATH=src pytest -q

