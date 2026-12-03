URL ?= https://sherpa.pocketfm.com/academy/write-your-episodes/cliffhangers
STACK ?= premium
MODE ?= api
.PHONY: setup run lean test samples note pdf readme-table
setup:
	uv venv .venv && . .venv/bin/activate && uv pip install -e ".[fetch,dev]" && python -m playwright install chromium
run:
	. .venv/bin/activate && python -m agent run $(URL) --stack $(STACK) --mode $(MODE)
lean:
	. .venv/bin/activate && python -m agent run $(URL) --stack lean
test:
	. .venv/bin/activate && python -m pytest -q
samples:
	. .venv/bin/activate && python scripts/run_samples.py
note:
	. .venv/bin/activate && python scripts/build_note.py && python scripts/check_writing.py
pdf:
	. .venv/bin/activate && python scripts/build_note.py && python scripts/build_pdf.py
readme-table:
	. .venv/bin/activate && python scripts/readme_table.py
