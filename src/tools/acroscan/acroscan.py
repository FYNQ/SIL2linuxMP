#!/usr/bin/env python
"""
/*******************************************************************************
   * Copyright (c) 2015 Hitachi India Pvt. Ltd.
  // Licensed under The GNU General Public License, version 2 (the "License");
  // you may not use this file except in compliance with the License.
  // You may obtain a copy of the License at
  //
  //    https://www.gnu.org/licenses/old-licenses/gpl-2.0.en.html
  //
  // Unless required by applicable law or agreed to in writing, software
  // distributed under the License is distributed on an "AS IS" BASIS,
  // WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
  // See the License for the specific language governing permissions and
  // limitations under the License.
  * Contributors:
  * Hitachi India Pvt. Ltd. - script development, fixing bugs of implementation
*******************************************************************************/
"""

import os, sys

def getAcronymsSet():

    acroFilePath = '../../../share/SIL2Linux_Abbreviations.tex'
    if not os.path.exists(acroFilePath):
        print('\"' + acroFilePath + '\" does\'t exist.')
        sys.exit(1)

    acronyms = set()
    with open(acroFilePath) as f:
        for line in f:
            if line.startswith('\\newacronym{'):
                acronyms.add(tuple(line.replace('}', '').split('{')[1:3]))

    return acronyms


def getTeXFileList(pathname):

    if not os.path.exists(pathname):
        print('\"' + pathname + '\" does\'t exist.')
        sys.exit(1)

    if not os.path.isdir(pathname):
        texList = [pathname]
    else:
        texList = [(pathname if pathname.endswith('/') else pathname + '/') + f for f in os.listdir(pathname) if f.endswith('.tex')]
        if not texList:
            print('No *.tex file found in directory \"' + pathname + '\"')
            sys.exit(1)

    return texList


def scanAcronyms(acroSet, texFilePath):

    replacedTexContents = ''
    texContents = []
    with open(texFilePath) as f:
        texContents = f.readlines()

    for lineNum, texLine in enumerate(texContents):
        for acronyms in acroSet:
            index = -1
            while True:
                index = texLine.find(acronyms[1], index + 1)
                if index == -1:
                    break
                if index + len(acronyms[1]) < len(texLine):
                    c = texLine[index + len(acronyms[1])]
                    if c.isalnum() and c != 's':
                        continue
                if 0 < index:
                    if texLine[index - 1].isalnum():
                        continue

                print(texFilePath.split('/')[-1] + ':' + str(lineNum + 1) + '\t' + \
                      texLine[:index] + '\033[7;93m' + acronyms[1] + '\033[0m' + texLine[index + len(acronyms[1]):-1])

#                res = input(' Replace \033[7;92m' + acronyms[1] + '\033[0m with 0:\\gls{' + acronyms[0] + '}, 1:\\glspl{' + \
#                      acronyms[0] + '}, 2:\\acrshort{' + acronyms[0] + '}, or 3:ignore ? > ')
#
#                if res == '0':
#                    texLine = texLine[:index] + '\\gls{' + acronyms[0] + '}' + texLine[index + len(acronyms[1]):]
#                elif res == '1':
#                    texLine = texLine[:index] + '\\glpl{' + acronyms[0] + '}' + texLine[index + len(acronyms[1]):]
#                elif res == '2':
#                    texLine = texLine[:index] + '\\acrchort{' + acronyms[0] + '}' + texLine[index + len(acronyms[1]):]
#                else:
#                    pass
#
#                ...
#                Would it be better if this script also takes a role to replace those found acronyms with TeX commands ??

#                texLine = texLine[:index] + '\\gls{' + acronyms[0] + '}' + texLine[index + len(acronyms[1]):]

        replacedTexContents += texLine

    return replacedTexContents


def replaceTexFile(texFile, replacedTexContents):

    with open(texFile, 'w') as f:
        f.write(replacedTexContents)


if __name__=="__main__":

    if len(sys.argv) != 2 or '-h' in ''.join(sys.argv):
        print('This script scans TeX files if defined acronyms still exist in non-TeX command form.')
        print('It\'s intended to help us refactor TeX documents to clean-up acronym words in TeX files.')
        print('Usage: ./acroscan.py <directory path or TeX file path>')
        print('\tDirectory path(relative or absolute) should contain one or more *.tex files.')
        print('\tOr single TeX file path can be specified instead of directory path.')
        print('\tIt tries to read \"../../../share/SIL2Linux_Abbreviations.tex\" in the SIL2LinuxMP repository.')
        print('\tThis should be called from \"SIL2LinuxMP/src/tools/acroscan\", or change the hardcoded path in this script.')
        print('Example:')
        print('$ cd SIL2LinuxMP/src/tools/acroscan')
        print('$ ./acroscan.py ../../../pm/pm_docs/SMP/')
        print(' -> You will be getting the following output.')
        print('    <TeX filename>:<line num>  <acronims-highlighted string>')
        sys.exit(0)

    acroSet = getAcronymsSet()
    for texFile in getTeXFileList(sys.argv[1]):
        scanAcronyms(acroSet, texFile)
        # not sure if it's safe to overwrite the scanned TeX files...
        #replaceTexFile(texFile, scanAcronyms(acroSet, texFile))
