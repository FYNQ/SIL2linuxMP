#!/usr/bin/env python
#
# Plot Kernel Release Cycle Data for Linux v2.6.x
#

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
for yr in range(2005, 2016, 1):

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
		if(mjr == 2.0):
			rel = float(re.split('-', re.split('\.',	tmplist[i][3])[2])[0]) 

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

## plot title
g('set title "Kernel Release Cycles" tc rgb "orange"')

## x-axis settings
g('set xlabel "Release time in days" tc rgb "orange"')
g('set xrange [0:3700]')
g('set xtics ("2005" 0, "2006" 365, "2007" 365*2, "2008" 365*3, \
			"2009" 365*4, "2010" 365*5, "2011" 365*6, "2012" 365*7, \
			"2013" 365*8, "2014" 365*9, "2015" 365*10)')

## y-axis settings
g('set ylabel "Kernel Release v2.6.x" tc rgb "orange"')
g('set yrange [10.0:40.0]')
# only ytics for long-term releases
g('set ytics ("v2.6.16" 16.0, "v2.6.27" 27.0, "v2.6.32" 32.0, "v2.6.34" 34.0)')

## facilitate viewing 
g('set grid')

## labels and arrows
## see "http://people.duke.edu/~hpgavin/gnuplot.html"
g('set label "Long-Term" at 33,19.0 tc rgb "orange"')
g('set arrow from 190,18.0 to 380,16.0')
g('set label "Long-Term" at 400,37.0 tc rgb "orange"')
g('set arrow from 630,36 to 1300,27')
g('set arrow from 630,36 to 1729,32')
g('set arrow from 630,36 to 1890,34')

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

## finally, do the plot
g.plot(gplotdata)
print "Done."

