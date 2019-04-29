#!/usr/bin/env Rscript

read_input_file <- function(filename) {

    taginfo <- read.table(filename, header=FALSE,  col.names=c("YEAR", "MONTH", "COMMITS", "NMCOMMITS", "SOB", "RB", "AB", "ATLEAST1", "ATLEAST2", "ATLEAST3", "ATLEAST4", "ATLEAST5", "ATLEAST6"))
    taginfo
}

subsys_map <- read.table('linux_subsys', sep=";", col.names = c("SUBSYS", "PATH"))

for (ss in subsys_map$SUBSYS) {
    tablename <- ss
    fname <- paste("tag_data_", ss, sep="")
    assign(tablename, read_input_file(fname))
}

postscript("acked_ARCH.eps", horizontal=F, width=50, height=4, paper="special", onefile=F)

#for (ss in subsys_map$SUBSYS) {
#for (ss in c("ARCH", "ARCH_x86", "KERNEL", "INIT", "NET", "DRIVERS")){
xlabs <- paste(get("ARCH")$MONTH, "/", get("ARCH")$YEAR, sep="")
plot(100/get("ARCH")$NMCOMMITS*get("ARCH")$AB, xaxt = "n", type="l", lty=1, lwd=2,col='red', ylim=range(c(0,100)))
lines(100/get("ARCH_x86")$NMCOMMITS*get("ARCH_x86")$AB, xaxt = "n", type="l", lty=1, lwd=2,col='blue', ylim=range(c(0,100)))
lines(100/get("ARCH_ARM64")$NMCOMMITS*get("ARCH_ARM64")$AB, xaxt = "n", type="l", lty=1, lwd=2,col='green', ylim=range(c(0,100)))
lines(100/get("ARCH_ARM")$NMCOMMITS*get("ARCH_ARM")$AB, xaxt = "n", type="l", lty=1, lwd=2,col='yellow', ylim=range(c(0,100)))
lines(100/get("ARCH_ALPHA")$NMCOMMITS*get("ARCH_ALPHA")$AB, xaxt = "n", type="l", lty=1, lwd=2,col='brown', ylim=range(c(0,100)))
lines(100/get("ARCH_MIPS")$NMCOMMITS*get("ARCH_MIPS")$AB, xaxt = "n", type="l", lty=1, lwd=2,col='orange', ylim=range(c(0,100)))
axis(1, at=seq(1, length(xlabs)), labels = FALSE)
lnames <- c("all", "x86", "arm64", "arm", "alpha", "mips")
legend('topright', lnames , lty=1, col=c('red', 'blue', 'green', 'yellow', 'brown', 'orange'), bty='n', cex=.75)
#}

text(x=seq(1, length(xlabs)),  par("usr")[3] - 0.2, labels=xlabs, srt=45, pos=1, xpd=TRUE, cex=1.5)
dev.off()

postscript("reviewed_ARCH.eps", horizontal=F, width=50, height=4, paper="special", onefile=F)

xlabs <- paste(get("ARCH")$MONTH, "/", get("ARCH")$YEAR, sep="")
plot(100/get("ARCH")$NMCOMMITS*get("ARCH")$RB, xaxt = "n", type="l", lty=1, lwd=2,col='red', ylim=range(c(0,100)))
lines(100/get("ARCH_x86")$NMCOMMITS*get("ARCH_x86")$RB, xaxt = "n", type="l", lty=1, lwd=2,col='blue', ylim=range(c(0,100)))
lines(100/get("ARCH_ARM64")$NMCOMMITS*get("ARCH_ARM64")$RB, xaxt = "n", type="l", lty=1, lwd=2,col='green', ylim=range(c(0,100)))
lines(100/get("ARCH_ARM")$NMCOMMITS*get("ARCH_ARM")$RB, xaxt = "n", type="l", lty=1, lwd=2,col='yellow', ylim=range(c(0,100)))
lines(100/get("ARCH_ALPHA")$NMCOMMITS*get("ARCH_ALPHA")$RB, xaxt = "n", type="l", lty=1, lwd=2,col='brown', ylim=range(c(0,100)))
lines(100/get("ARCH_MIPS")$NMCOMMITS*get("ARCH_MIPS")$RB, xaxt = "n", type="l", lty=1, lwd=2,col='orange', ylim=range(c(0,100)))
axis(1, at=seq(1, length(xlabs)), labels = FALSE)
lnames <- c("all", "x86", "arm64", "arm", "alpha", "mips")
legend('topright', lnames , lty=1, col=c('red', 'blue', 'green', 'yellow', 'brown', 'orange'), bty='n', cex=.75)

text(x=seq(1, length(xlabs)),  par("usr")[3] - 0.2, labels=xlabs, srt=45, pos=1, xpd=TRUE, cex=1.5)
dev.off()

postscript("reviewed_EXP.eps", horizontal=F, width=50, height=4, paper="special", onefile=F)

xlabs <- paste(get("ARCH")$MONTH, "/", get("ARCH")$YEAR, sep="")
plot(100/get("KERNEL")$NMCOMMITS*get("KERNEL")$RB, xaxt = "n", type="l", lty=1, lwd=2,col='red', ylim=range(c(0,100)))
lines(100/get("IPC")$NMCOMMITS*get("IPC")$RB, xaxt = "n", type="l", lty=1, lwd=2,col='orange', ylim=range(c(0,100)))
lines(100/get("DRIVERS")$NMCOMMITS*get("DRIVERS")$RB, xaxt = "n", type="l", lty=1, lwd=2,col='blue', ylim=range(c(0,100)))
lines(100/get("NET")$NMCOMMITS*get("NET")$RB, xaxt = "n", type="l", lty=1, lwd=2,col='green', ylim=range(c(0,100)))
axis(1, at=seq(1, length(xlabs)), labels = FALSE)
lnames <- c("kernel", "ipc", "drivers", "net")
legend('topright', lnames , lty=1, col=c('red','orange', 'blue', 'green'), bty='n', cex=.75)

text(x=seq(1, length(xlabs)),  par("usr")[3] - 0.2, labels=xlabs, srt=45, pos=1, xpd=TRUE, cex=1.5)
dev.off()

postscript("acked_EXP.eps", horizontal=F, width=50, height=4, paper="special", onefile=F)
xlabs <- paste(get("ARCH")$MONTH, "/", get("ARCH")$YEAR, sep="")
plot(100/get("KERNEL")$NMCOMMITS*get("KERNEL")$AB, xaxt = "n", type="l", lty=1, lwd=2,col='red', ylim=range(c(0,100)))
lines(100/get("IPC")$NMCOMMITS*get("IPC")$AB, xaxt = "n", type="l", lty=1, lwd=2,col='orange', ylim=range(c(0,100)))
lines(100/get("DRIVERS")$NMCOMMITS*get("DRIVERS")$AB, xaxt = "n", type="l", lty=1, lwd=2,col='blue', ylim=range(c(0,100)))
lines(100/get("NET")$NMCOMMITS*get("NET")$AB, xaxt = "n", type="l", lty=1, lwd=2,col='green', ylim=range(c(0,100)))
axis(1, at=seq(1, length(xlabs)), labels = FALSE)
lnames <- c("kernel", "ipc", "drivers", "net")
legend('topright', lnames , lty=1, col=c('red','orange', 'blue', 'green'), bty='n', cex=.75)

text(x=seq(1, length(xlabs)),  par("usr")[3] - 0.2, labels=xlabs, srt=45, pos=1, xpd=TRUE, cex=1.5)
dev.off()

