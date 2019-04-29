#!/usr/bin/env Rscript

library(reshape2)

read_mcc_file <- function(filename) {
    mcc_data <- read.table(filename, header=FALSE, col.names=c("MMCC", "MCC", "NRSTATEMENTS", "FIRSTLINE", "NRLINES", "FILE", "FUNCTION"))
    mcc_data
}

get_subsysname_from_filename <- function(filename, prefix) {
    subsys_name <- unlist(strsplit(filename, prefix))[2]
    subsys_name
}

args <- commandArgs(TRUE)
file_prefix = args[1]

filenames <- list.files(pattern = paste("^", file_prefix, sep=""))

fulldata <- data.frame()

for (fname in filenames) {
    subsys <- get_subsysname_from_filename(fname, file_prefix)
    tablename <- paste("mcc_", subsys, sep="")
    assign(tablename, read_mcc_file(fname))
    assign(tablename, cbind(get(tablename), SUBSYS=subsys))
    fulldata <-  rbind(fulldata, get(tablename))
}

image_width = 0.5 * length(filenames)

postscript("boxplot_subsys_no_outliers.eps", horizontal=F, width=image_width, height=10, paper="special", onefile=F)
par(mfrow=c(2,1))
boxplot(MCC~SUBSYS, data=fulldata, outline=FALSE, las=2, main="MCC of subsystems")
boxplot(NRLINES~SUBSYS, data=fulldata, outline=FALSE, las=2, main="Function length of subsystems")
dev.off()

postscript("boxplot_subsys_with_outliers.eps", horizontal=F, width=image_width, height=10, paper="special", onefile=F)
par(mfrow=c(2,1))
boxplot(MCC~SUBSYS, data=fulldata, outline=TRUE, las=2, main="MCC of subsystems")
boxplot(NRLINES~SUBSYS, data=fulldata, outline=TRUE, las=2, main="Function length of subsystems")
dev.off()

