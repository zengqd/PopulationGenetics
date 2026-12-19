# Task: Population structure (STRUCTURE, NJ tree, DAPC)
# Input: archived result tables under the project data root
# Output: QC tables and figures in the output directory
# Run: Rscript 02_population_structure.R [output_dir]; set env PST_ROOT to the data root

args <- commandArgs(TRUE)
out <- if(length(args)) args[1] else "review_output/R/02_population_structure"
dir.create(out, recursive=TRUE, showWarnings=FALSE)
root <- Sys.getenv("PST_ROOT", unset = ".")
read <- function(...) read.csv(file.path(root,...),check.names=FALSE,
                               encoding="UTF-8", stringsAsFactors=FALSE)
save_table <- function(x,name) write.csv(x,file.path(out,name),row.names=FALSE)
# 2. Checks and displays of previously exported population results
tag <- "K7_G3_flipped_consistent_colors_G1_K10_blocks_K8_purple_below_blue"
q <- read(paste0("structure_K2_K10_final_",tag,"_source_data.csv"))
qs <- aggregate(q ~ K + x,q,sum)
stopifnot(setequal(unique(q$K),2:10),all(is.finite(q$q)),all(q$q>=0 & q$q<=1))
qs$error <- abs(qs$q-1)
save_table(aggregate(error ~ K,qs,max),"Q_max_deviation.csv")
pdf(file.path(out,"structure.pdf"),width=12,height=8)
par(mfrow=c(9,1),mar=c(.3,4,.3,.5))
for(k in 2:10){
  b <- subset(q,K==k)
  b <- b[order(b$x,b$component_num),]
  stopifnot(all(table(b$x)==k))
  top <- ave(b$q,b$x,FUN=cumsum)
  plot.new()
  plot.window(range(b$x)+c(-.5,.5),c(0,1),xaxs="i",yaxs="i")
  rect(b$x-.5,top-b$q,b$x+.5,top,col=b$color,border=NA)
  mtext(paste0("K=",k),2,las=1)
}
dev.off()
trees <- file.path(root,"phylogenetic_tree_3period","outputs_all1976_boundary17/trees",
  paste0(c("p1_2021_04_2022_06","p2_2022_07_2023_06","p3_2023_07_2024_09"),"_NJ_tree.nwk"))
stopifnot(length(trees)==3)
pdf(file.path(out,"NJ.pdf"),width=8,height=8)
for(f in trees){
  tr <- ape::read.tree(f)
  stopifnot(!anyDuplicated(tr$tip.label))
  ape::plot.phylo(tr,type="fan",show.tip.label=FALSE,main=basename(f))
}
dev.off()
u <- read.csv("dapc_province_qc/individual_coordinates.csv")
g <- factor(u$ProvinceCode)
pal <- hcl.colors(nlevels(g),"Dark 3")
pdf(file.path(out,"DAPC.pdf"),width=9,height=6)
par(mar=c(4,4,2,9))
plot(u$LD1,u$LD2,col=pal[g],pch=16,cex=.55,xlab="LD1",ylab="LD2")
legend("topright",inset=c(-.19,0),xpd=NA,legend=levels(g),col=pal,pch=16,bty="n")
dev.off()
capture.output(sessionInfo(),file=file.path(out,"session.txt"))
