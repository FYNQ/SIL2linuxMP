#!/usr/bin/env Rscript

library(lubridate)

#options(echo=TRUE) # show commands
args <- commandArgs(trailingOnly = TRUE)
print(args)

filename <- args[1]

dtbugs<- read.table(filename, header=FALSE)
attach(dtbugs)
mean_dt = mean(V1)
print("Mean: ")
print(seconds_to_period(mean_dt))
median_dt = median(V1)
print("Median: ")
print(seconds_to_period(median_dt))
detach(dtbugs)

dt<-lapply(dtbugs, seconds_to_period)
days<-lapply(dt, day)
attach(days)
postscript(paste(filename,".eps",sep=""), horizontal=F, width=4, height=4, 
             paper="special", onefile=F)
hist(V1, 100, xlab="bug-lifetime in days", main=paste("bug-lifetime ",filename))
dev.off()
