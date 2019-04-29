#!/usr/bin/env python

import Gnuplot
import re             # python regex
from git import Repo  # python git

# obtain git repo object
repo = Repo('./linux-stable')
# get all tags from repo object
tags = repo.tags

###### 1) First obtain raw commit data ######
rawlist = [] 
# looping through all tags
for i, t in enumerate(tags):

	# tags in v2.6.11 releases got issues - skip 'em	
	if (re.match('v2.6.11', tags[i].name)):
		continue
	
	date = t.commit.committed_date
	## tm_year, tm_mon, tm_yday, tag name
	rawlist.append([date[0], date[1], date[7], t.name])

####### 2) Then prepare GNU Plot data #######
yidx, gplotdata = 0, []
for yr in range(2015, 2016, 1):

	tmplist = [x for x in rawlist if x[0] == yr]

	## sort-in-place ordering according to day of the year
	tmplist.sort(key=lambda tmplist: tmplist[2])

	ylist  = [] ## will contain gnu plot coordinate info for a given year
	for i, v in enumerate(tmplist):
	
		coordn = [] ## holds a single gnu plot coordinate

		## obtain x-coordinate "day of release"
		coordn.append(tmplist[i][2])
	
		# obtain y-axis "release" coordinate value	
		mjr = float(re.split('v', re.split('\.', tmplist[i][3])[0])[1])
		if(mjr == 4.0):
			rel = float(re.split('-', re.split('\.',	tmplist[i][3])[1])[0]) 

			coordn.append(rel)
			ylist.append(coordn)

	for i, v in enumerate(ylist): 
		ylist[i][0] += yidx * 365    ## ignoring leap years

	if(tmplist[-1][1] == 12): ## check month info if end-of-year of reached
		yidx += 1

	gplotdata.extend(ylist)

###### 3) Obtain GNU Plot ######
print "Plotting data..."

g = Gnuplot.Gnuplot(persist = 1)

## Plot title
g('set title "Kernel Release Cycles" tc rgb "orange"')

## x-axis settings
g('set xlabel "Release time in days for 2015" tc rgb "orange"')
g('set xrange [0:365]')
g('set xtics ("Jan" 0, "Feb" 31, "Mar" 59, "Apr" 90, "May" 120, \
			"Jun" 150, "Jul" 180, "Aug" 211, "Sep" 242, "Oct" 272, "Nov" 303, \
			"Dec" 333)')

## y-axis settings
g('set ylabel "Kernel Release v4.x" tc rgb "orange"')
g('set yrange [-0.99:2.0]')
g('set ytics ("v4.0" 0.0, "v4.1" 1.0, "v4.2" 2.0)')

## facilitate viewing
g('set grid')


############### A few gnuplot "terminal" options ###############
#
# To view full listing of availables with gnuplot, run:
#
#		  gnuplot> set terminal
#
# 1) To obtain PostScript graphics, uncomment the following two lines:
g('set term postscript')
g('set output "gplot_output.eps"')
# 
# 2) For PNG terminal, uncomment the following two lines:
#g('set term png')
#g('set output "gplot_output.png"')
#
# 3) For JPEG terminal, uncomment the following two lines:
#g('set term jpeg')
#g('set output "gplot_output.jpg"')
#
# 4) To obtain latex "picture" commands, uncomment the following two lines:
#g('set term latex')
#g('set output "gplot_output.tex"')
#
# 5) For plot output on display, comment all of the above term options
#
#############################################################

g.plot(gplotdata)
print "Done."

