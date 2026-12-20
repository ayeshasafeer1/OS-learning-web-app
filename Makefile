# Python project: "build" means creating the virtual environment and installing the dependencies.
# Needs GNU make. On Windows run it from Git Bash or WSL, or just type the commands shown in README.md.
ifeq ($(OS),Windows_NT)
    PYTHON ?= python
    VENV_PY = venv/Scripts/python.exe
else
    PYTHON ?= python3
    VENV_PY = venv/bin/python
endif

.PHONY: help setup run test samples clean

help:
	@echo "make setup    create venv/ and install requirements.txt and pytest"
	@echo "make run      start the web app at http://127.0.0.1:5000"
	@echo "make test     run the automated tests in tests/"
	@echo "make samples  check every file pair in samples/"
	@echo "make clean    remove caches"

setup:
	$(PYTHON) -m venv venv
	$(VENV_PY) -m pip install -r requirements.txt pytest

run:
	cd src && ../$(VENV_PY) app.py

test:
	$(VENV_PY) -m pytest tests

samples:
	$(VENV_PY) samples/run_samples.py

clean:
	$(PYTHON) -c "import shutil; [shutil.rmtree(p, ignore_errors=True) for p in (\"src/__pycache__\", \"tests/__pycache__\", \".pytest_cache\")]"
