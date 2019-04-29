#!/usr/bin/env Rscript

sort_by_kernelversion <- function(unsorted) {
    split_versions <- as.data.frame(matrix(ncol = 3, nrow = length(unsorted)))
    colnames(split_versions) <- c("major", "minor", "dot")
    vind <- 0
    for (version in unsorted){
        vind <- vind + 1
        tmp <- unlist(strsplit(version, "[.]"))
        if (is.na(tmp[3]))
            tmp[3] <- 0
        split_versions[vind, 'major'] <- as.integer(tmp[1])
        split_versions[vind, 'minor'] <- as.integer(tmp[2])
        split_versions[vind, 'dot'] <- as.integer(tmp[3])
    }

    ret <- split_versions[with(split_versions, order(split_versions["major"], split_versions["minor"], split_versions["dot"])), ]
    ret
}


filenames <- list.files(pattern = "^pmccabe_v")

kernelversions = "INIT"
myind <- 0
for (filename in filenames) {
    myind <- myind + 1
    kernelversions[myind]<-unlist(strsplit(filename, "v"))[2]
}

sorted_versions <- sort_by_kernelversion(kernelversions)

# Read all files into tables.
for (file in filenames) {
    tablename <- paste("mcc_", file, sep="")
    assign(tablename, read.table(file, header=FALSE, col.names=c("MMCC", "MCC", "NRSTATEMENTS", "FIRSTLINE", "NRLINES", "FILE", "FUNCTION")))
}


med_versions <- as.data.frame(matrix(ncol = 5, nrow = length(kernelversions)))
stats_versions <- as.data.frame(matrix(ncol = 2, nrow = length(kernelversions)))
colnames(med_versions) <- c("version", "median_MCC", "mean_MCC", "median_funclen", "mean_funclen")
colnames(stats_versions) <- c("version", "nrfuncs")

for (v in seq(1, length(kernelversions))) {
    if (sorted_versions[v, "dot"] > 0) {
        med_versions[v, "version"] <- paste("v", sorted_versions[v, "major"], ".", sorted_versions[v, "minor"], ".", sorted_versions[v, "dot"], sep="")
        stats_versions[v, "version"] <- paste("v", sorted_versions[v, "major"], ".", sorted_versions[v, "minor"], ".", sorted_versions[v, "dot"], sep="")
    } else {
        med_versions[v, "version"] <- paste("v", sorted_versions[v, "major"], ".", sorted_versions[v, "minor"], sep="")
        stats_versions[v, "version"] <- paste("v", sorted_versions[v, "major"], ".", sorted_versions[v, "minor"], sep="")
    }

    fname <- paste("mcc_pmccabe_", med_versions[v, "version"], sep="")

    med_versions[v, "median_MCC"] <- median(get(fname)$MCC)
    med_versions[v, "mean_MCC"] <- mean(get(fname)$MCC)
    med_versions[v, "median_funclen"] <- median(get(fname)$NRLINES)
    med_versions[v, "mean_funclen"] <- mean(get(fname)$NRLINES)
    stats_versions[v, "nrfuncs"] <- length(get(fname)$NRLINES)
}

print(med_versions)

postscript("nrfuncs.eps", horizontal=F, width=100, height=4, paper="special", onefile=F)
plot(stats_versions$nrfuncs, xaxt = "n", type="l", lty=1, lwd=2)
axis(1, at=seq(1, length(med_versions$version)), labels = FALSE)
text(x=seq(1, length(med_versions$version)),  par("usr")[3] - 0.2, labels=med_versions$version, srt=45, pos=1, xpd=TRUE, cex=0.5)
dev.off()
 
postscript("MCC_Median.eps", horizontal=F, width=100, height=4, paper="special", onefile=F)
plot(med_versions$median_MCC, xaxt = "n", type="l", lty=1, lwd=2)
axis(1, at=seq(1, length(med_versions$version)), labels = FALSE)
text(x=seq(1, length(med_versions$version)),  par("usr")[3] - 0.2, labels=med_versions$version, srt=45, pos=1, xpd=TRUE, cex=0.5)
dev.off()

postscript("MCC_Mean.eps", horizontal=F, width=100, height=4, paper="special", onefile=F)
plot(med_versions$mean_MCC, xaxt="n", type="l", lty=1, lwd=2)
axis(1, at=seq(1, length(med_versions$version)), labels = FALSE)
text(x=seq(1, length(med_versions$version)),  par("usr")[3] - 0.2, labels=med_versions$version, srt=45, pos=1, xpd=TRUE, cex=0.5)
dev.off()

postscript("funclen_Median.eps", horizontal=F, width=100, height=4, paper="special", onefile=F)
plot(med_versions$median_funclen, xaxt="n", type="l", lty=1, lwd=2)
axis(1, at=seq(1, length(med_versions$version)), labels = FALSE)
text(x=seq(1, length(med_versions$version)),  par("usr")[3] - 0.2, labels=med_versions$version, srt=45, pos=1, xpd=TRUE, cex=0.5)
dev.off()

postscript("funclen_Mean.eps", horizontal=F, width=100, height=4, paper="special", onefile=F)
plot(med_versions$mean_funclen, xaxt="n", type="l", lty=1, lwd=2)
axis(1, at=seq(1, length(med_versions$version)), labels = FALSE)
text(x=seq(1, length(med_versions$version)),  par("usr")[3] - 0.2, labels=med_versions$version, srt=45, pos=1, xpd=TRUE, cex=0.5)
dev.off()

