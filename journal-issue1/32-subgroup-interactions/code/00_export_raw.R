# Reads the Pairwise70 .rda files and writes ONE scratch file (outside the paper folder, deleted after the run)
# with the raw columns needed to compute study effects. Study-level; never an output of the study.
args <- commandArgs(trailingOnly=TRUE)
dd <- args[1]; out <- args[2]
fs <- sort(list.files(dd, pattern="\\.rda$", full.names=TRUE))
cols <- c("Analysis.group","Analysis.number","Subgroup","Subgroup.number","Study","GIV.Mean","GIV.SE",
 "Experimental.mean","Experimental.SD","Experimental.cases","Experimental.N","Control.mean","Control.SD","Control.cases","Control.N",
 "O.E","Variance","Mean","review_doi")
L <- vector("list", length(fs))
for (i in seq_along(fs)) {
  e <- new.env(); n <- load(fs[i], e); d <- get(n[1], e)
  for (cc in cols) if (!cc %in% names(d)) d[[cc]] <- NA
  d <- d[, cols]; d$Subgroup <- as.character(d$Subgroup); d$Study <- as.character(d$Study); d$review_doi <- as.character(d$review_doi)
  d$review <- sub("\\.rda$","",basename(fs[i])); L[[i]] <- d
}
D <- do.call(rbind, L)
write.csv(D, out, row.names=FALSE, na="")
cat("rows", nrow(D), "files", length(fs), "\n")
