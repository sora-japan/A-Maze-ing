CONFIG = config.txt
MAIN = a_maze_ing.py
VENV = .venv

install:
	python3 -m venv ${VENV}
	${VENV}/bin/pip install -r requirements.txt

run:
	python3 ${MAIN} ${CONFIG}

debug:
	python3 -m pdb ${MAIN} ${CONFIG}

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 .
	mypy . --strict

.PHONY: install run debug clean lint lint-strict
