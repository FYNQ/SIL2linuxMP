#!/usr/bin/env Rscript

library(plyr)
library(ggplot2)
library(reshape2)
library(gridExtra)

args = commandArgs(trailingOnly=TRUE)

if (length(args)!=1) {
	stop("Usage: plot.R <folder>", call.=FALSE)
}


# the same as colMeans but for std deviation
colSds <- function (x, na.rm=FALSE) apply(X=x, MARGIN=2, FUN=sd, na.rm=na.rm)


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


plot_means_sds <- function(fs_with_names, col_name) {
	p <- ggplot()

	for (fs in fs_with_names) {

		if (length(fs[[1]]) == 1) {
			data <- data.frame(fs[[1]][[1]]$timestamp, fs[[1]][[1]][[col_name]], fs[[2]])
			colnames(data) <- c("timestamp", "mean", "name")
			p <- p + geom_line(data=data, aes(x=timestamp, y=mean, group=name, colour=name))
		}
		else {

			data_arr <- laply(fs[[1]], function(x) x[[col_name]])
			means <- colMeans(data_arr)
			sds <- colSds(data_arr)

			data <- data.frame(fs[[1]][[1]]$timestamp, means-sds, means, means+sds, fs[[2]])
			colnames(data) <- c("timestamp", "minus", "mean", "plus", "name")

			p <- p + geom_line(data=data, aes(x=timestamp, y=minus, group=name, colour=name)) +
					geom_line(data=data, aes(x=timestamp, y=mean, group=name, colour=name)) +
					geom_line(data=data, aes(x=timestamp, y=plus, group=name, colour=name))
		}
	}
	p <- p + xlab("timestamp") +
			ylab(col_name) +
			ggtitle(col_name)
	return(p)
}


unique_heatmap_plot <- function(data, col_name, ylim, color='steelblue') {
	count <- length(data)
	rows <- nrow(data[[1]])
	data_list <- llply(data, function(x) x[[col_name]])
	# max_val <- max(laply(data, max))
	max_val <- ylim

	occurence_count <- vector('list', max_val)
	for (i in seq(max_val)) {
		occurence_count[[i]] <- Reduce("+", llply(data_list, function(x) match(x, i, nomatch=0)))
	}
	occurence_count <- array(as.numeric(unlist(occurence_count)), dim=c(rows, max_val))

	d <- data.frame(data[[1]]$timestamp, occurence_count)
	colnames(d)[1] <- "timestamp"
	m_d <- melt(d, "timestamp")
	colnames(m_d) <- c("timestamp", "unique", "runs")
	p <- (ggplot(data=m_d, aes(x=timestamp, y=unique, fill=runs)) +
		geom_tile() +
		scale_fill_gradient(low = "white", high = color))

	return(p)
}

# plots mean-graph for total, executed and coverage and 'heat'-graph for unique
create_plots <- function(filesystem_names) {

	load <- function(fs_name) {
		fs <- lapply(Sys.glob(paste(args[1], "/run_*_", fs_name, ".log.csv", sep='')), readParseTs)
		fs <- dropRowsToMin(fs)
		return(fs)
	}

	filesystems <- llply(filesystem_names, load)

	max_unique <- 0
	for (fs in filesystems) {
		max_unique <- max(max_unique, max(laply(fs, function(x) max(x$unique))))
	}

	fs_with_names <- mapply(list, filesystems, filesystem_names, SIMPLIFY=F)

	for (fs in fs_with_names) {
		# asserting that all fs have the same amount of rows.
		heat <- unique_heatmap_plot(fs[[1]], "unique", max_unique, 'red')
		ggsave(paste("heatmap_", fs[[2]], ".png", sep=''))
	}

	p_total <- plot_means_sds(fs_with_names, "total") +
				scale_y_log10()
	p_cov <- plot_means_sds(fs_with_names, "coverage")
	p_exe <- plot_means_sds(fs_with_names, "executed")

	grid.arrange(p_total, p_cov, p_exe, ncol=2)

	g <- arrangeGrob(p_total, p_cov, p_exe, ncol=2)
	ggsave("plots.png", g)
}

X11()
create_plots(c("btrfs", "ext2", "ext3", "ext4", "jfs", "reiserfs", "xfs"))

# wait until window is closed
while (!is.null(dev.list())) Sys.sleep(1)
