.PHONY: all

targets=presentation.pdf report.pdf
common=backports.tex aggregated_zero.tex backport_percentage.tex

all: $(targets)

backport_percentage.tex: backport_percentage.csv

%.pdf: %.tex $(common)
	# run 2 times for references etc.
	xelatex $<
	xelatex $<

.PHONY clean:
	rm -f *.aux *.log *.nav *.out *.toc *.snm *.vrb *.pdfpc $(targets)
