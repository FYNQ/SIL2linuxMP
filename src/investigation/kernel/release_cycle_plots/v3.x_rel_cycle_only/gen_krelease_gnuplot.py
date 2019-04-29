#!/usr/bin/env python
#
# Plot Kernel Release Cycle data for Linux v3.x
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
for yr in range(2011, 2016, 1):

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
		if(mjr == 3.0):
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
g('set xlabel "Release time in days" tc rgb "orange"')
g('set xrange [0:1700]')
g('set xtics ("2011" 0, "2012" 365, "2013" 365*2, \
			"2014" 365*3, "2015" 365*4, "2016" 365*5)')

## y-axis settings
g('set ylabel "Kernel Release v3.x" tc rgb "orange"')
g('set yrange [-1.0:20.0]')
# only ytics for long-term releases
g('set ytics ("v3.0" 0.0, "v3.2" 2.0, "v3.4" 4.0, "v3.10" 10.0, "v3.12" 12, "v3.14" 14.0)')

## facilitate viewing
g('set grid')

## labels and arrows
## see "http://people.duke.edu/~hpgavin/gnuplot.html"
g('set label "Long-Term" at 43,7.5 tc rgb "orange"')
g('set arrow from 150,7.0 to 151,0.0')
g('set arrow from 150,7.0 to 305,2.0')
g('set arrow from 150,7.0 to 450,4.0')
g('set label "Long-Term" at 365,17.5 tc rgb "orange"')
g('set arrow from 460,17.0 to 860,10.0')
g('set arrow from 460,17.0 to 985,12.0')
g('set arrow from 460,17.0 to 1120,14.0')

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

