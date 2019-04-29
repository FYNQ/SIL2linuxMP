#!/usr/bin/env Rscript

taginfo <- read.table('taginfo_sorted.txt', header=FALSE,  col.names=c("YEAR", "MONTH", "COMMITS", "NMCOMMITS", "SOB", "RB", "AB", "ATLEAST1", "ATLEAST2", "ATLEAST3", "ATLEAST4", "ATLEAST5", "ATLEAST6"))
xlabs <- paste(taginfo$MONTH, "/", taginfo$YEAR, sep="")

postscript("taginfo_percent_acked.eps", horizontal=F, width=50, height=4, paper="special", onefile=F)
plot(100/taginfo$NMCOMMITS*taginfo$AB, xaxt = "n", type="l", lty=1, lwd=2,col=sample(rainbow(10)) )
axis(1, at=seq(1, length(xlabs)), labels = FALSE)
text(x=seq(1, length(xlabs)),  par("usr")[3] - 0.2, labels=xlabs, srt=45, pos=1, xpd=TRUE, cex=1.5)
dev.off()

postscript("taginfo_percent_reviewed.eps", horizontal=F, width=50, height=4, paper="special", onefile=F)
plot(100/taginfo$NMCOMMITS*taginfo$RB, xaxt = "n", type="l", lty=1, lwd=2,col=sample(rainbow(10)) )
axis(1, at=seq(1, length(xlabs)), labels = FALSE)
text(x=seq(1, length(xlabs)),  par("usr")[3] - 0.2, labels=xlabs, srt=45, pos=1, xpd=TRUE, cex=1.5)
dev.off()

postscript("taginfo_percent_signed.eps", horizontal=F, width=50, height=4, paper="special", onefile=F)
plot(100/taginfo$NMCOMMITS*taginfo$SOB, xaxt = "n", type="l", lty=1, lwd=2,col=sample(rainbow(10)) )
axis(1, at=seq(1, length(xlabs)), labels = FALSE)
text(x=seq(1, length(xlabs)),  par("usr")[3] - 0.2, labels=xlabs, srt=45, pos=1, xpd=TRUE, cex=1.5)
dev.off()

postscript("taginfo_atleast.eps", horizontal=F, width=50, height=4, paper="special", onefile=F)
plot(100/taginfo$NMCOMMITS*taginfo$ATLEAST1, xaxt = "n", type="l", lty=1, lwd=2,col=sample(rainbow(10)), ylim=range(c(0,100)))
par(new = TRUE)
plot(100/taginfo$NMCOMMITS*taginfo$ATLEAST2, xaxt = "n", type="l", lty=1, lwd=2,col=sample(rainbow(10)), ylim=range(c(0,100)))
par(new = TRUE)
plot(100/taginfo$NMCOMMITS*taginfo$ATLEAST3, xaxt = "n", type="l", lty=1, lwd=2,col=sample(rainbow(10)), ylim=range(c(0,100)))
par(new = TRUE)
plot(100/taginfo$NMCOMMITS*taginfo$ATLEAST4, xaxt = "n", type="l", lty=1, lwd=2,col=sample(rainbow(10)), ylim=range(c(0,100)))
par(new = TRUE)
plot(100/taginfo$NMCOMMITS*taginfo$ATLEAST5, xaxt = "n", type="l", lty=1, lwd=2,col=sample(rainbow(10)), ylim=range(c(0,100)))
par(new = TRUE)
plot(100/taginfo$NMCOMMITS*taginfo$ATLEAST6, xaxt = "n", type="l", lty=1, lwd=2,col=sample(rainbow(10)), ylim=range(c(0,100)))
axis(1, at=seq(1, length(xlabs)), labels = FALSE)
text(x=seq(1, length(xlabs)),  par("usr")[3] - 0.2, labels=xlabs, srt=45, pos=1, xpd=TRUE, cex=1.5)
dev.off()


