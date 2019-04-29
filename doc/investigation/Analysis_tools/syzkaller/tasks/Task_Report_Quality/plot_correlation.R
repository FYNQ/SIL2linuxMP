#!/usr/bin/env Rscript

library(plyr)
library(ggplot2)
library(ggrepel)
library(reshape2)

args = commandArgs(trailingOnly=TRUE)

if (length(args)!=1) {
	stop("Usage: plot.R <folder>", call.=FALSE)
}


# read a csv and convert timestamp column to datetime
readParseTs <- function(x) {
	data <- read.csv(x)
	data <- mutate(data, timestamp = as.POSIXlt(timestamp))
	return(data)
}


# evens list of data frames by dropping trailing rows
dropRowsToMin <- function(data) {
	min_rows = min(laply(data, nrow))
	data <- llply(data, function(x){
		diff <- min_rows-nrow(x)
		if (diff < 0) return(head(x, diff))
		return(x)
	})
	return(data)
}

# plots mean-graph for total, executed and coverage and 'heat'-graph for unique
create_plots <- function(filesystem_names) {

	comp <- read.csv('comparison_data.csv', header=TRUE)
	comp <- subset(comp, version == "v4.4")

	load <- function(fs_name) {
		fs <- lapply(Sys.glob(paste(args[1], "/run_*_", fs_name, ".log.csv", sep='')), readParseTs)
		fs <- dropRowsToMin(fs)
		return(fs)
	}

	filesystems <- llply(filesystem_names, load)
	fs_with_names <- mapply(list, filesystems, filesystem_names, SIMPLIFY=F)

	unique_per_system <- data.frame(filesystem=character(), unique=integer())
	for (fs in fs_with_names) {
		last_uniques <- laply(fs[[1]], function(x) tail(x, 1)$unique)
		mean_unique <- mean(last_uniques)

		tmp <- data.frame(fs[[2]], mean_unique)
		names(tmp) <- c("filesystem", "unique")
		unique_per_system <- rbind(unique_per_system, tmp)
	}

	correlation <- merge(comp, unique_per_system, by="filesystem")

	g <- ggplot(data=correlation, aes(x=unique, y=patches, color=filesystem)) +
		geom_point() +
		geom_label_repel(aes(label=filesystem)) +
		theme(aspect.ratio=1)

	print(g)
	ggsave("correlation.png", g)
}

X11()
create_plots(c("btrfs", "ext2", "ext3", "ext4", "jfs", "reiserfs", "xfs"))

# wait until window is closed
while (!is.null(dev.list())) Sys.sleep(1)
