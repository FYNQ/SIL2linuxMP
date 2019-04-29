#!/usr/bin/python3

import fileinput

def eval_level(line):
   blanks = 0
   while line[blanks] is ' ':
      blanks += 1
   return int(blanks/4)


print('digraph G{')
print('rankdir=LR;')
print('size="1920,1080";')
print('node [fontsize=16,fontcolor=blue,style=filled,fillcolor=Wheat,shape=box];')

current_levels = []
last_level = -1
for line in fileinput.input():
    line = line.split(" <")[0].rstrip("\n")
    level = eval_level(line)

    if last_level < level:
       current_levels.append(line.strip(" "))

    if last_level > level:
       for i in range(0,last_level-level+1):
          current_levels.pop()
       current_levels.append(line.strip(" "))

    if last_level == level:
       current_levels.pop()
       current_levels.append(line.strip(" "))

    if level > 0:
       print('"{0}" -> "{1}";'.format(current_levels[level-1], current_levels[level]))
#    print ("{0}".format(current_levels))

    last_level = level


print('}')
