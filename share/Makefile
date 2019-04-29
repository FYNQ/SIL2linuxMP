#!/usr/bin/make --file
## tex.mk 2015 by Georg Schiesser <georg.schiesser@opentech.at>

## command used to build pdf from tex, keep it quiet
## MAYBE -synctex=1 -interaction=nonstopmode ## PRJ.synctex.gz
PDFLATEX := pdflatex -interaction=batchmode

## for every fig we generate a png, before we build pdfs
ALL_PNG += $(shell find . -type f | egrep .tex | xargs egrep -h "includegraphics" | egrep -v "%" | egrep -o "[A-Za-z0-9\_\/\.]*images/[A-Za-z0-9\_\/\-]*\.png")
BUILDME += $(ALL_PNG)
## for every svg we generate a eps, before we build pdfs
ALL_EPS += $(shell find . -type f | egrep .tex | xargs egrep -h "includegraphics" | egrep -v "%" | egrep -o "[A-Za-z0-9\_\/\.]*images/[A-Za-z0-9\_\/\-]*\.eps")
TMP_EPS_NOEXT := $(shell find . -type f | egrep .tex | xargs egrep "\\epsin" | egrep -v "%" | egrep -oh "[A-Za-z0-9\_\/\.]*images/[A-Za-z0-9\_\/\-]*")
ALL_EPS += $(foreach F,$(TMP_EPS_NOEXT),$F.eps)

BUILDME += $(ALL_EPS)

## for every tex with documentclass we build a pdf
PRJ_TEX := $(shell grep --files-with-matches documentclass *.tex)
PRJ_PDF := $(PRJ_TEX:%.tex=%.pdf)
BUILDME += $(PRJ_PDF)

## list of possible intermediate files, for each tex we remove the aux file
ALL_TEX := $(wildcard *.tex)
CLEANUP += $(ALL_TEX:%.tex=%.aux)
## ~ aux bak dvi fff idx ilg ind lof log lot nav out pdf ps snm swp toc ttt vrb
CLEANUP += $(foreach TMP,log nav out toc snm vrb,$(PRJ_PDF:%.pdf=%.$(TMP)))
CLEANUP += $(foreach TMP,bbl bcf blg run.xml,$(PRJ_PDF:%.pdf=%.$(TMP)))
CLEANUP += $(foreach TMP,acn acr alg glg glo gls ist,$(PRJ_PDF:%.pdf=%.$(TMP)))

RET := 0

## we rebuild the pdfs every time, because deps are too specific
.PHONY: all clean $(PRJ_TEX)

all: $(BUILDME)
	$(RM) $(CLEANUP)
	@for P in $(patsubst %.png,%.fig,$(ALL_PNG)); do \
	   if test -f $$P; then \
	     $(RM) $$(echo $$P | cut -d"." -f1;).png ; \
	   fi; \
	done
	@for P in $(patsubst %.eps,%.svg,$(ALL_EPS)); do \
	   if test -f $$P; then \
	     $(RM) $$(echo $$P | cut -d"." -f1;).eps ; \
	   fi; \
	done
	! grep -q HAZOP_Repos/ $*.tex || rm share/../doc/review/Use-Case/HAZOP_Repos/*.tex

%.png: %.fig
	@if test -f $*.fig; then \
	  fig2dev -m 4 -L png $*.fig $*.png; \
	fi

%.eps: %.svg
	@if test -f $*.svg; then \
	  inkscape -E $*.eps $*.svg; \
	fi

%.pdf: %.tex
	! grep -q HAZOP_Repos/ $*.tex || bash -c 'pushd share/../doc/review/Use-Case/HAZOP_Repos/ && bash build_all.sh && popd'
	$(PDFLATEX) $*.tex; echo $$? > RETVAL1
	## check if the project file calls makeglossaries
	! grep -q makeglossaries $*.tex || makeglossaries $*
	test ! -e $*.bcf || biber $*
	$(PDFLATEX) $*.tex; echo $$? > RETVAL2
	$(PDFLATEX) $*.tex; echo $$? > RETVAL3
	@if test -f $*.pdf ; then \
	  if [ "$(cat RETVAL1)" != "0" -a "$(cat RETVAL2)" != "0" -a "$(cat RETVAL3)" != "0" ] ; then \
           tput setaf 0; \
           echo "SUCCESS building: $(shell pwd)/$*.pdf"; \
          else \
           tput setaf 1; \
	   echo "ERROR building: $(shell pwd)/$*.pdf"; \
          fi \
        else \
           tput setaf 1; \
	   echo "ERROR building: $(shell pwd)/$*.pdf"; \
	fi
	rm -rf RETVAL*
	tput setaf 0 \; echo "Aborting ...";

clean:
	$(RM) $(CLEANUP)
