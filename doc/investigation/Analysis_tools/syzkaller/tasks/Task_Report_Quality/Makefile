.PHONY: all

all: Plan.png correlation_argumentation.pdf

correlation_argumentation.pdf: correlation_argumentation.tex
	 pdflatex $<
	 pdflatex $<

Plan.png: Plan.gsn
	python2 $(shell locate ogsn.py | head -n 1) -g Plan.gsn -o Plan.png
	rm file.dot

