PYTHON ?= python3

.PHONY: verify reproduce checksums paper

verify:
	$(PYTHON) src/verify.py
	$(PYTHON) src/verify_cycles.py
	$(MAKE) checksums

reproduce:
	$(PYTHON) src/verify.py --full
	$(PYTHON) src/verify_cycles.py
	$(MAKE) checksums

checksums:
	cd data && sha256sum --check SHA256SUMS

paper:
	@if command -v latexmk >/dev/null 2>&1; then \
		cd paper && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex; \
	else \
		cd paper && pdflatex -interaction=nonstopmode -halt-on-error main.tex && \
		pdflatex -interaction=nonstopmode -halt-on-error main.tex; \
	fi
