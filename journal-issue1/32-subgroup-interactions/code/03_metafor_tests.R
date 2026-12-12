# REML Wald QM (common tau2) and FE Q-between via metafor. Args: in.json out.csv [threshold] ; only analyses with sub_perm when mode=val
suppressMessages({library(jsonlite); library(metafor)})
a <- commandArgs(trailingOnly=TRUE); mas <- fromJSON(a[1], simplifyVector=FALSE); thr <- if (length(a)>=3) as.numeric(a[3]) else 1e-5
mode <- if (length(a)>=4) a[4] else "all"
one <- function(yi, vi, sub) {
  s <- factor(sub); r <- list(p_reml=NA_real_, p_fe=NA_real_, tau2=NA_real_, conv=0)
  f <- tryCatch(suppressWarnings(rma(yi=yi, vi=vi, mods=~s, method="REML", test="z", control=list(threshold=thr, maxiter=100))), error=function(e) NULL)
  if (!is.null(f)) { r$p_reml <- f$QMp; r$tau2 <- f$tau2; r$conv <- 1 }
  g <- tryCatch(suppressWarnings(rma(yi=yi, vi=vi, mods=~s, method="FE")), error=function(e) NULL)
  if (!is.null(g)) r$p_fe <- g$QMp
  r }
res <- list()
for (m in mas) {
  if (mode=="val" && is.null(m$sub_perm)) next
  yi <- as.numeric(unlist(m$yi)); vi <- as.numeric(unlist(m$vi)); r <- one(yi, vi, unlist(m$sub))
  row <- data.frame(ma_id=m$ma_id, p_reml=r$p_reml, p_fe=r$p_fe, tau2=r$tau2, conv=r$conv)
  if (mode=="val") { q <- one(yi, vi, unlist(m$sub_perm)); row$pp_reml <- q$p_reml; row$pp_fe <- q$p_fe; row$pp_tau2 <- q$tau2; row$pp_conv <- q$conv }
  res[[length(res)+1]] <- row }
write.csv(do.call(rbind, res), a[2], row.names=FALSE)
cat("done", length(res), "metafor", as.character(packageVersion("metafor")), R.version.string, "\n")
