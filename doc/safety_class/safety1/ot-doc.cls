%
% ot-doc.cls
% $Log: ot-doc.cls,v $
% Revision 1.1  2005/01/20 19:25:29  hofrat
% first shot for bash intro
%
% Revision 1.1  2005/01/19 12:44:09  hofrat
% vi manual added
%
% Revision 1.1  2004/09/12 07:41:40  hofrat
% a very brief intro to vi
%
% Revision 1.1  2004/05/30 18:55:42  hofrat
% bproc intro - first shot - michael don't look at the spelling !
%
% Revision 1.1  2004/05/27 12:50:06  florianb
% quality plan template
%
% Revision 1.2  2004/04/25 16:11:35  matthias
% cvs log facility has been added
%


\NeedsTeXFormat{LaTeX2e}
\pdfoutput=1

\LoadClass[a4paper,11pt,pdftex,german,english,pointednumbers,
	headsepline]{scrartcl}

\RequirePackage[pdftex]{hyperref} % hyperlinks in the final PDF document
\RequirePackage[german,english]{varioref} % references in changing styles
\RequirePackage{xspace}   % spaces after macros
\RequirePackage{calc}     % to do length calculations
\RequirePackage[pdftex]{graphicx} % graphics package
\RequirePackage[pdftex]{color}    % color package
\RequirePackage[latin1]{inputenc} % encoding of the input file
\RequirePackage{afterpage} % to handle the float pages

% Title and table of contents at start of document

\AtBeginDocument{
\maketitle % title
%\pagestyle{headings}
\pagenumbering{roman} % table of contents with roman page numbers

\newpage
\tableofcontents
\newpage
%\pagenumbering{arabic} % document with arabic page numbers

% Set parameters
\setlength{\parskip}{1.5 ex plus 1 ex minus 0.5 ex}
\setlength{\parindent}{0 em}
\sloppy

}
\AtEndDocument{
}
