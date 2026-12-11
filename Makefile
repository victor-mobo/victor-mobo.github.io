# Single entry point. `make` builds, `make serve` previews at http://localhost:8000
.PHONY: all serve publish pdf
all:
	.venv/bin/python build.py
serve: all
	cd _site && python3 -m http.server 8000
publish:
	./publish.sh "$(m)"
# Proposal PDF (needs pandoc + pdflatex; run locally, commit the PDF in files/)
pdf:
	.venv/bin/python make_pdf.py
