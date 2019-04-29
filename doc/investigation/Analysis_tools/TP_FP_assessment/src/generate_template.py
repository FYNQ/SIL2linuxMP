from __future__ import print_function
import numpy as np

from pylatex import Document, Section, Subsection, Tabular, Math, TikZ, Axis, \
    Plot, Figure, Matrix, Alignat, NoEscape, Package, Command, UnsafeCommand, NewPage, Hyperref, Table, Center
from pylatex.utils import italic, escape_latex
from pylatex.base_classes import Arguments, Options
import argparse
import os
import pandas as pd
import subprocess

import sys
if (sys.version_info < (3, 0)):
    from imp import reload
    reload(sys)
    sys.setdefaultencoding('utf8')




class MyDocument(Document):
    def __init__(self, documentclass,geometry_options):
        super(MyDocument,self).__init__(documentclass=documentclass,geometry_options=geometry_options)

    def generate_preambule(self, title):
        self.preamble.append(Command('title', title))
        self.preamble.append(Command('date', NoEscape(r'\today')))
        self.append(NoEscape(r'\begin{minipage}[h]{\textwidth} \maketitle  \end{minipage} \input{info} '))
        self.append(Command('tableofcontents'))

        # add packeges
        self.preamble.append(Package('standalone'))
        self.preamble.append(Package('babel', 'english'))
        self.preamble.append(Package('listings'))
        self.preamble.append(Package('courier'))
        self.preamble.append(Package('color'))
        self.preamble.append(Package('mdframed','framemethod=tikz'))
        self.preamble.append(Package('seqsplit'))
        self.preamble.append(Package('titlesec'))
        self.preamble.append(Package('hyperref'))
        self.preamble.append(Package('tocloft'))
        
        self.preamble.append(NoEscape(r" \makeatletter %\
            \@ifpackagelater{listings}{2018/09/02}%\
            { %\
                \makeatletter %\
            \let\old@lstKV@SwitchCases\lstKV@SwitchCases %\
            \def\lstKV@SwitchCases#1#2#3{} %\
            \makeatother %\
            \usepackage{lstlinebgrd} %\
            \makeatletter %\
            \let\lstKV@SwitchCases\old@lstKV@SwitchCases %\
            \lst@Key{numbers}{none}{ %\
            	\def\lst@PlaceNumber{\lst@linebgrd} %\
            	\lstKV@SwitchCases{#1} %\
            	{none:\\% %\
            		left:\def\lst@PlaceNumber{\llap{\normalfont %\
            				\lst@numberstyle{\thelstnumber}\kern\lst@numbersep}\lst@linebgrd}\\ %\
            		right:\def\lst@PlaceNumber{\rlap{\normalfont %\
            				\kern\linewidth \kern\lst@numbersep %\
            				\lst@numberstyle{\thelstnumber}}\lst@linebgrd} %\
            	}{\PackageError{Listings}{Numbers #1 unknown}\@ehc}} %\
            \makeatother %\
            } %\
            { %\
                \usepackage{lstlinebgrd} %\
            } %\
             \makeatother"))



        self.preamble.append(NoEscape(r"\newmdtheoremenv[%\
            hidealllines=true,%\
            leftline=true,%\
            innertopmargin=0pt,%\
            innerbottommargin=0pt,%\
            linewidth=4pt,%\
            linecolor=gray!40,%\
            innerrightmargin=0pt,%\
            ]{definitionii}{Definition}"))

        #self.preamble.append(Command('UseRawInputEncoding'))

        self.preamble.append(
            Command('titleformat*', arguments=Arguments(NoEscape('\section'), NoEscape("\large \\bfseries \sffamily"))))

        ew_env = UnsafeCommand('renewcommand', '\cftsecfont',
                               extra_arguments=['\\normalsize'])

        self.preamble.append(ew_env)

        ew_env = UnsafeCommand('renewcommand', '\cftsecpagefont',
                               extra_arguments=['\\normalsize'])

        self.preamble.append(ew_env)

        # define colors
        self.preamble.append(
            Command('definecolor', arguments=Arguments('RuleBackgroundColor', 'rgb', '0.86,0.94,0.88')))
        self.preamble.append(
            Command('definecolor', arguments=Arguments('ToolBackgroundColor', 'rgb', '0.96,0.94,0.88')))
        self.preamble.append(
            Command('definecolor', arguments=Arguments('ErrorBackgroundColor', 'rgb', '0.96,0.94,0.98')))
        self.preamble.append(
            Command('definecolor', arguments=Arguments('ExplanationBackgroundColor', 'rgb', '0.86,0.94,0.98')))
        self.preamble.append(
            Command('definecolor', arguments=Arguments('ToolRuleBackgroundColor', 'rgb', '0.86,0.84,0.88')))
        self.preamble.append(Command('definecolor', arguments=Arguments('RuleBorderColor', 'rgb', '0.29,0.39,0.68')))

        self.preamble.append(Command('definecolor', arguments=Arguments('mygreen', 'rgb', '0.1,0.5,0.1')))
        self.preamble.append(Command('definecolor', arguments=Arguments('mygray', 'rgb', '0.5,0.5,0.5')))
        self.preamble.append(Command('definecolor', arguments=Arguments('mymauve', 'rgb', '0.58,0,0.82')))

        # append new definitions
        self.preamble.append(Command('lstset', NoEscape(r"%\
             basicstyle=\fontsize{9.3}{13}\selectfont\ttfamily,%basic font size\
             backgroundcolor=\color{white},   % choose the background color; you must add \usepackage{color} or \usepackage{xcolor}\
             breakatwhitespace=false,         % sets if automatic breaks should only happen at whitespace\
             breaklines=true,                 % sets automatic line breaking\
             captionpos=b,                    % sets the caption-position to bottom\
             commentstyle=\color{mygreen},    % comment style\
             deletekeywords={...},            % if you want to delete keywords from the given language\
             escapeinside={\#\%*}{*)'},          % if you want to add LaTeX within your code\
             inputencoding=utf8,                % \
             extendedchars=false,              % \
             %frame=single,                           % adds a frame around the code\
             keepspaces=true,                 % keeps spaces in text, useful for keeping indentation of code (possibly needs columns=flexible)\
             keywordstyle=\color{blue},       % keyword style\
             language=C++,                    % the language of the code\
             otherkeywords={&,|,!,...},           % if you want to add more keywords to the set\
             numbers=left,                    % where to put the line-numbers; possible values are (none, left, right)\
             numbersep=10pt,                   % how far the line-numbers are from the code\
             numberstyle=\tiny\color{mygray}, % the style that is used for the line-numbers\
             rulecolor=\color{black},         % if not set, the frame-color may be changed on line-breaks within not-black text (e.g. comments (green here))\
             showspaces=false,                % show spaces everywhere adding particular underscores; it overrides 'showstringspaces'\
             showstringspaces=false,          % underline spaces within strings only\
             showtabs=false,                  % show tabs within strings adding particular underscores\
             stepnumber=1,                    % the step between two line-numbers. If it's 1, each line will be numbered\
             stringstyle=\color{mymauve},     % string literal style\
             tabsize=4,                       % sets default tabsize to 2 spaces\
             %title=\lstname                   % show the filename of files included with \lstinputlisting; also try caption instead of title\
               ")))


        new_comm = UnsafeCommand('newcommand', '\CoccinelleRuleXX', options=5,
                                 extra_arguments=r"%\
             %\AddContentsLine{#1}{#2}% \
             \bigskip%\
             \begin{mdframed}[backgroundcolor=RuleBackgroundColor,%\
                 linecolor=RuleBorderColor,%\
                 linewidth=1pt]%\
                 \raggedright \textbf{Rule #1 (#2)} \newline Description from cocci script \newline \texttt{ \scriptsize{#3}}  \newline \href{#4}{#5}  %\label{#2}\
             \end{mdframed}\nopagebreak%\
         ")
        self.preamble.append(new_comm)

        new_comm = UnsafeCommand('newcommand', '\RuleXX', options=2,
                                 extra_arguments=r"%\
             %\AddContentsLine{#1}{#2}% \
             \bigskip%\
             \begin{mdframed}[backgroundcolor=RuleBackgroundColor,%\
                 linecolor=RuleBorderColor,%\
                 linewidth=1pt]%\
                 \raggedright \textbf{Rule #1} \newline Description: \newline {#2}\
             \end{mdframed}\nopagebreak%\
         ")
        self.preamble.append(new_comm)

        # Define the new command
        new_comm2 = UnsafeCommand('newcommand', '\ToolOutput', options=1,
                                  extra_arguments=r"%\
              \begin{mdframed}[backgroundcolor=ToolBackgroundColor,%\
             linecolor=RuleBorderColor,%\
             linewidth=1pt]%\
             \raggedright \textbf{Output from the tool} \newline #1  %\
              \end{mdframed}\nopagebreak%\
                 ")
        self.preamble.append(new_comm2)

        # Define the new command
        new_comm3 = UnsafeCommand('newcommand', '\ErrorAssessment', options=3,
                                  extra_arguments=r"%\
                 \begin{mdframed}[backgroundcolor=ErrorBackgroundColor,%\
                     linecolor=RuleBorderColor,%\
                     linewidth=1pt]%\
                     \raggedright \textbf{Error assessment:}  #1 \newline%\
                     \raggedright \textbf{Confidence of the assessment:}  #2 \newline %\
                     \raggedright \textbf{Assessment based on what kind of knowledge:}  #3  %\
                 \end{mdframed}\nopagebreak%\
                         ")
        self.preamble.append(new_comm3)

        new_comm4 = UnsafeCommand('newcommand', '\BasicExplanation', options=1,
                                  extra_arguments=r"%\
             \begin{mdframed}[backgroundcolor=ExplanationBackgroundColor,%\
                 linecolor=RuleBorderColor,%\
                 linewidth=1pt]%\
                 \raggedright \textbf{Explanation} \newline #1 %\
                 \end{mdframed}\nopagebreak%\
                         ")
        self.preamble.append(new_comm4)

        new_comm4 = UnsafeCommand('newcommand', '\ExtendedExplanation', options=7,
                                  extra_arguments=r"%\
             \begin{mdframed}[backgroundcolor=ExplanationBackgroundColor,%\
                 linecolor=RuleBorderColor,%\
                 linewidth=1pt]%\
                 \raggedright \textbf{Explanation} \newline #1  %\
                 \newline {\bf Link to the email with the patch:} \href{#2}{#3}%\
        \newline {\bf When this issue was introduced to the kernel:} #4%\
        \newline {\bf When this issue was fixed:} #5%\
        \newline {\bf When this cocci rule (or important change) was introduced:} #6%\
        \newline {\bf Git commit id:} #7%\
             \end{mdframed}\nopagebreak%\
                         ")
        self.preamble.append(new_comm4)

        # Define the new command
        new_comm4a = UnsafeCommand('newcommand', '\RuleIsRationale', options=2,
                                   extra_arguments=r"%\
                    \begin{mdframed}[backgroundcolor=ToolRuleBackgroundColor,%\
                        linecolor=RuleBorderColor,%\
                        linewidth=1pt]%\
                        \raggedright \textbf{Comments about the rule} \newline   %\
        \textit{Is rule description correct, sufficient and explaining its rationality (in questionable cases)?}\newline #1  \newline%\
        \textit{What needs to be changed in the rule implementation/description?} \newline #2%\
                    \end{mdframed}\nopagebreak%\
                                ")
        self.preamble.append(new_comm4a)

        # Define the new command
        new_comm5 = UnsafeCommand('newcommand', '\WhereError', options=1,
                                  extra_arguments=r"\smallskip\textcolor[rgb]{0.29,0.39,0.68}{\textbf{#1}}\nopagebreak")
        self.preamble.append(new_comm5)

    def fill_abstract(self, abstract):
        self.append(NoEscape(r'\bigskip \begin{abstract}' + abstract + '\end{abstract} '))
        self.append(NewPage())

    def parse_errors_filename(self, filename):
        cocci_name = []
        linux_filename_with_error = []
        line_with_error = []
        cocci_warning = []
        with open(filename, 'r') as f:
            for line in f.readlines():
                line = line.rstrip().split(":")
                cocci_name.append(line[0])
                linux_filename_with_error.append(os.path.normpath(line[1]))
                line_with_error.append(line[2])
                cocci_warning.append(":".join(line[4:]))

        return cocci_name, linux_filename_with_error, line_with_error, cocci_warning

    def find_cocci_path(self, filename, inputpath):
        path = None
        for r, d, f in os.walk(inputpath):
            for files in f:
                if files == filename:
                    path = os.path.join(r, files)
        return path

    def read_cocci_desc(self, filename):
        description = ''
        with open(filename, 'r') as f:
            for line in f.readlines():
                if "virtual" in line:
                    break
                description = description + line

        return description

    def includeTexFile(self,filename):
        self.append(Command('input',filename))

    def find_coccinelle_rule(self,rule_name,kernel_version):
        cocci_rule = '_'.join(rule_name.split("_")[1:]).split(".")[0] + '.cocci'

        cocci_path = self.find_cocci_path(cocci_rule, dir_linux)

        if cocci_path is None:
            return None, None
        cocci_description = self.read_cocci_desc(cocci_path)

        path_splited = '/'.join(cocci_path.split("/")[1:])
        web_adress_cocci = 'https://elixir.bootlin.com/linux/'+kernel_version+'/source/' + path_splited
        cocci_output = {'cocci_rule': cocci_rule, 'cocci_description': cocci_description, 'web_adress_cocci': web_adress_cocci}
        return cocci_output, cocci_rule

    def generate_content(self, errors_filename, dir_linux, comments_file, cocci_categories,kernel_version):

        cocci_group = None
        if cocci_categories is not '':
            cocci_group = pd.read_csv(cocci_categories)
        doc.append(Command('chapter',"Errors assessment"))



        if comments_file is '':
            self.generate_preliminary_content(errors_filename, dir_linux,cocci_group, kernel_version)
        else:
             self.generate_final_content(errors_filename, dir_linux, comments_file,cocci_group,kernel_version)

    def generate_preliminary_content(self, errors_filename, dir_linux,cocci_group,kernel_version):
        rule_name, linux_filename_with_error, line_with_error, message_from_tool = doc.parse_errors_filename(
            errors_filename)

        for i in range(0, len(rule_name)):
            self.append(Command('sloppy'))
            with doc.create(Section(linux_filename_with_error[i], label=False)):

                cocci_output,cocci_name = self.find_coccinelle_rule(rule_name[i],kernel_version)
                if  cocci_output is not None:
                    rule_type = 'Not classified yet!'
                    if cocci_group is not None:
                        id = cocci_group.index[cocci_group['Rule'] == cocci_output['cocci_rule']]
                        rule_type = cocci_group['ErrorType'][id].to_string()

                    new_command = Command('CoccinelleRuleXX', arguments=Arguments(cocci_output['cocci_rule'],'Error type: '+ rule_type, cocci_output['cocci_description'],
                                                                                  NoEscape(cocci_output['web_adress_cocci']),
                                                                        ' Link to sources at bootlin.com'))
                else:
                    # here your method to load description for your rule
                    current_rule=rule_name[i].split("|")
                    description = "Add description of your rule"
                    if len(current_rule)>1:
                        description = current_rule[1]
                    new_command = Command('RuleXX', arguments=Arguments(current_rule[0],description))
                self.append(new_command)

                new_command = Command('ToolOutput', message_from_tool[i])
                self.append(new_command)

                new_command = Command('ErrorAssessment', arguments=Arguments("========True positive========","How certain you are","Basede on what type of knowledge you used"))
                self.append(new_command)

                new_command = Command('BasicExplanation', "========Explanation why this is the error or not.=======")
                self.append(new_command)

                new_command = Command('RuleIsRationale', arguments=Arguments( "Explanation 1", "Explanation 2"))
                self.append(new_command)

                new_command = Command('WhereError', "Code listing - error in line: " + line_with_error[i] + " ")
                self.append(new_command)

                web_adress = 'https://elixir.bootlin.com/linux/'+kernel_version+'/source/' + linux_filename_with_error[
                    i] + '#L' + line_with_error[i]

                self.append(Command('href', NoEscape(web_adress), options=None,
                                    extra_arguments='  Link to the sources at bootlin.com: ' +
                                                    linux_filename_with_error[i]))

                line_id = int(line_with_error[i])
                shift = 50
                min_line = max(1, line_id - shift)
                max_line = line_id + shift
                options = Options('language = C', 'firstline =' + str(min_line), 'lastline =' + str(max_line),
                                  'firstnumber =' + str(min_line), NoEscape(
                        'linebackgroundcolor={\ifnum\\value{lstnumber}=' + str(line_id) + '\color{green!35}\\fi}'))
                new_command = Command('lstinputlisting',
                                      NoEscape(os.path.join(dir_linux, linux_filename_with_error[i])), options=options)
                self.append(new_command)

                self.append(NewPage())

    def generate_final_content(self, errors_filename, dir_linux, comments_file,cocci_group,kernel_version):
        rule_name, linux_filename_with_error, line_with_error, message_from_tool = doc.parse_errors_filename(
            errors_filename)

        df = pd.read_csv(comments_file)
        df = df.replace(np.nan, '', regex=True)

        # print(df.head(5))
        rule_type = []
        for i in range(0, len(rule_name)):
            with doc.create(Section(linux_filename_with_error[i], label=False)):



                cocci_output, cocci_rule_name = self.find_coccinelle_rule(rule_name[i],kernel_version)

                if cocci_output is not None:
                    rule_name[i] = cocci_rule_name
                    if (cocci_output['cocci_rule'] == df['File'][i]):
                        print("The name of file should be the same")
                    rule_type.append( 'Not classified yet!')
                    if cocci_group is not None:
                        id = cocci_group.index[cocci_group['Rule'] == cocci_output['cocci_rule']]
                        rule_type[i] = cocci_group['ErrorType'].values[id][0]

                    new_command = Command('CoccinelleRuleXX',
                                          arguments=Arguments(cocci_output['cocci_rule'], 'Error type: ' + rule_type[i],
                                                              cocci_output['cocci_description'],
                                                              NoEscape(cocci_output['web_adress_cocci']),
                                                              ' Link to sources at bootlin.com'))
                else:
                    # here your method to load description for your rule
                    current_rule=rule_name[i].split("|")
                    description = "Add description of your rule"
                    if len(current_rule)>1:
                        description = current_rule[1]
                        rule_name[i] = current_rule[0]
                    new_command = Command('RuleXX', arguments=Arguments(current_rule[0],description))            
                self.append(new_command)

                new_command = Command('ToolOutput', message_from_tool[i])
                self.append(new_command)

                new_command = Command('ErrorAssessment', arguments=Arguments(df['Assessment'][i], df['Confidence'][i] , df['Knowledge'][i] ))
                self.append(new_command)

                when_introduced = ''
                git_sha = df['Introduced'][i]
                if  "true" in df['Assessment'][i].lower() and git_sha is not '':
                    blame_command = "git blame --date=format:'___%Y-%m-%d___' -L "+line_with_error[i]+",+1 -- "+ \
                                     linux_filename_with_error[i]+" | pcregrep -o1 -i '.*___(.*)___.*'"

                    process = subprocess.Popen(blame_command, cwd=dir_linux, shell=True, close_fds=True,
                                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                    out, err = process.communicate()
                    when_introduced = out.decode("utf-8").rstrip()

                    blame_command = "git blame -L " + line_with_error[i] + ",+1 -- " + linux_filename_with_error[i]

                    process = subprocess.Popen(blame_command, cwd=dir_linux, shell=True, close_fds=True,
                                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                    out, err = process.communicate()
                    git_sha = out.decode("utf-8").rstrip().split(" ")[0]



                new_command = Command('ExtendedExplanation', arguments=Arguments(df['Explanation'][i],\
                NoEscape(df['Proposed'][i]),df['Proposed'][i],when_introduced,\
                df['Fixed'][i],df['WhenRuleIntroduced'][i],git_sha))
                self.append(new_command)

                new_command = Command('RuleIsRationale',
                                      arguments=Arguments( df['RuleSanity'][i], df['RuleAdjustment'][i]))
                self.append(new_command)

                new_command = Command('WhereError', "Code listing - error in line: " + line_with_error[i] + " ")
                self.append(new_command)

                web_adress = 'https://elixir.bootlin.com/linux/'+kernel_version+'/source/' + linux_filename_with_error[
                    i] + '#L' + line_with_error[i]

                self.append(Command('href', NoEscape(web_adress), options=None,
                                    extra_arguments='  Link to the sources at bootlin.com: ' +
                                                    linux_filename_with_error[i]))

                if df['LineStart'][i] is '':
                    line_id = int(line_with_error[i])
                    shift = 50
                    min_line = str(max(1, line_id - shift))
                    max_line = str(line_id + shift)
                else:
                    line_id = line_with_error[i]
                    min_line = str(int(df['LineStart'][i]))
                    max_line = str(int(df['LineStop'][i]))


                print("Currently processed warning: "+str(i))
                options = Options('language = C', 'firstline =' + min_line, 'lastline =' + max_line,
                                  'firstnumber =' + min_line, NoEscape(
                        'linebackgroundcolor={\ifnum\\value{lstnumber}=' + str(line_id) +','+str(int(line_id)+1) + '\color{green!35}\\fi}'))
                new_command = Command('lstinputlisting',
                                      NoEscape(os.path.join(dir_linux, linux_filename_with_error[i])), options=options)
                self.append(new_command)

                self.append(NewPage())

        doc.append(Command('chapter', "Results"))

        stats = df['Assessment'].value_counts()


        with doc.create(Center()) as centered:
            with centered.create(Table(position="!htb")) as table:
                table.append(NoEscape('\centering'))
                with table.create(Tabular("lc")) as tabular:
                    tabular.add_hline()
                    tabular.add_row(["Assessment type","Cardinality"])
                    tabular.add_hline()

                    for i in range(len(stats)):
                        tabular.add_row([stats.index[i], str(stats[i])])

                    tabular.add_hline()
                table.add_caption("Summary of assessments")

        stats2 = df[['Assessment','Confidence']].groupby(['Assessment','Confidence']).size()
        with doc.create(Center()) as centered:
            with centered.create(Table(position="!htb")) as table:
                table.append(NoEscape('\centering'))
                with table.create(Tabular("llc")) as tabular:
                    tabular.add_hline()
                    tabular.add_row(["Assessment type","Confidence","Cardinality"])
                    tabular.add_hline()

                    for i in range(len(stats2)):
                        tabular.add_row([stats2.index.get_level_values(0)[i], stats2.index.get_level_values(1)[i],stats2.values[i]])

                    tabular.add_hline()
                table.add_caption("Summary  of assessments by confidence")
        df['Rule'] = rule_name

        df2=df[ df['Assessment'].str.lower().str.contains("true") ]
        stats2 = df2[['Assessment', 'Rule']].groupby(['Assessment', 'Rule']).size()
        with doc.create(Center()) as centered:
            with centered.create(Table(position="!htb")) as table:
                table.append(NoEscape('\centering'))
                with table.create(Tabular("llc")) as tabular:
                    tabular.add_hline()
                    tabular.add_row(["Assessment type", "Rule", "Cardinality"])
                    tabular.add_hline()

                    for i in range(len(stats2)):
                        tabular.add_row([stats2.index.get_level_values(0)[i], stats2.index.get_level_values(1)[i],
                                         stats2.values[i]])

                    tabular.add_hline()
                table.add_caption("Summary of assessments by rule")
        if rule_type:
            df['RuleType'] = rule_type
            df2 = df[df['Assessment'].str.lower().str.contains("true")]
            stats2 = df2[['Assessment', 'RuleType']].groupby(['Assessment', 'RuleType']).size()
            with doc.create(Center()) as centered:
                with centered.create(Table(position="!htb")) as table:
                    table.append(NoEscape('\centering'))
                    with table.create(Tabular("llc")) as tabular:
                        tabular.add_hline()
                        tabular.add_row(["Assessment type", "Rule Type", "Cardinality"])
                        tabular.add_hline()

                        for i in range(len(stats2)):
                            tabular.add_row([stats2.index.get_level_values(0)[i], stats2.index.get_level_values(1)[i],
                                             stats2.values[i]])

                        tabular.add_hline()
                    table.add_caption("Summary of assessments by rule type")

        df['DirName'] = df['File'].str.split("/", 1, expand=True)[0]
        df2 = df[df['Assessment'].str.lower().str.contains("true")]
        stats2 = df2[['Assessment', 'DirName']].groupby(['Assessment', 'DirName']).size()
        with doc.create(Center()) as centered:
            with centered.create(Table(position="!htb")) as table:
                table.append(NoEscape('\centering'))
                with table.create(Tabular("llc")) as tabular:
                    tabular.add_hline()
                    tabular.add_row(["Assessment type", "Directory", "Cardinality"])
                    tabular.add_hline()

                    for i in range(len(stats2)):
                        tabular.add_row([stats2.index.get_level_values(0)[i], stats2.index.get_level_values(1)[i],
                                         stats2.values[i]])

                    tabular.add_hline()
                table.add_caption("Summary of assessments by directories")



if __name__ == '__main__':

    parser = argparse.ArgumentParser()
    parser.add_argument("--errors_filename", help="Path to the filename where your errors are collected")
    parser.add_argument("--report_filename", help="Name of the file with your report")
    parser.add_argument("--dir_linux", help="Path to your linux kernel sources")

    parser.add_argument("--config_name", help="The name of your Linux configuration file", default='')

    parser.add_argument("--comments",
                        help="The name of file with comments in csv format that will be included to the final version \
                        of the document", default='')
    parser.add_argument("--cocci_categories", help="The name of file with Coccinelle rules classification", default='')

    parser.add_argument("--tool_name", help="The name of your tool", default='')

    parser.add_argument("--kernel_version", help="Put version of your kernel code e.g. v4.19-rc1")


    args = parser.parse_args()

    if args.errors_filename:
        errors_filename = args.errors_filename

    if args.report_filename:
        results_file = args.report_filename

    if args.dir_linux:
        dir_linux = args.dir_linux

    config_name = ''
    if args.config_name:
        config_name = args.config_name

    comments_file = ''
    if args.comments:
        comments_file = args.comments

    cocci_categories = ''
    if args.cocci_categories:
        cocci_categories = args.cocci_categories

    tool_name = ''
    if args.tool_name:
        tool_name = args.tool_name


    if args.kernel_version:
        kernel_version = args.kernel_version

    title = tool_name +" - trending on tool findings - " + config_name


    geometry_options = {"tmargin": "2cm", "lmargin": "2cm", "rmargin": "2cm"}
    doc = MyDocument('report',geometry_options)

    doc.generate_preambule(title)
    doc.includeTexFile("abstract")
    print("Generate the content of the document")
    doc.includeTexFile("introduction")
    doc.generate_content(errors_filename, dir_linux, comments_file, cocci_categories,kernel_version)
    doc.includeTexFile("conclusions")
    print("Start document compilation")
    doc.generate_pdf(results_file, clean_tex=False)
    print("Document compilation was finished")
