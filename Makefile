.PHONY: verify lint test hygiene numbers experiments evidence pages

verify: hygiene lint test numbers

hygiene:
	python3 tools/check_repo_hygiene.py

lint:
	python3 tools/check_lint.py

test:
	PYTHONPATH=src python3 tools/run_tests.py

numbers:
	python3 tools/check_numbers.py

experiments:
	PYTHONPATH=src python3 experiments/run_all.py

evidence:
	PYTHONPATH=src python3 tools/generate_evidence.py

pages:
	python3 tools/build_pages.py
