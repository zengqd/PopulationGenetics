# Task: Relative migration (Nm) matrix summary
# Input: archived result tables under the project data root
# Output: QC tables and figures in the output directory
# Run: Rscript 04_gene_flow.R [output_dir]; set env PST_ROOT to the data root

args <- commandArgs(TRUE)
out <- if(length(args)) args[1] else "review_output/R/04_gene_flow"
dir.create(out, recursive=TRUE, showWarnings=FALSE)
root <- Sys.getenv("PST_ROOT", unset = ".")
read <- function(...) read.csv(file.path(root,...),check.names=FALSE,
                               encoding="UTF-8", stringsAsFactors=FALSE)
save_table <- function(x,name) write.csv(x,file.path(out,name),row.names=FALSE)
# 4. Matrix-level checks only. Exclude self-comparisons.
nm <- as.matrix(read.csv(file.path(root,"region9_gene_flow/Nm_only/region9_Nm_matrix.csv"),
                         row.names=1,check.names=FALSE))
stopifnot(nrow(nm)==9,identical(rownames(nm),colnames(nm)))
v <- nm[row(nm)!=col(nm)]
stopifnot(all(is.finite(v)),all(v>=0 & v<=1))
save_table(data.frame(entries=length(v),minimum=min(v),median=median(v),
                      maximum=max(v)),"relative_Nm_summary.csv")
capture.output(sessionInfo(),file=file.path(out,"session.txt"))
