# ST-056, table rows 2 and 3. The review's pooled rate of abnormal scans at 12-24 months, refitted.
# Supplementary Figure S1, page 15: abnormal scans / patients scanned, in printed order.
late <- c("44/190","24/347","6/84","140/233","17/36","48/63","60/64","178/270","18/18","41/41","45/62","56/144","47/57","13/25","96/256","68/105","49/91","30/31","30/47",ref71="46/125","50/60","53/209","52/101","19/19","114/123",ref79="123/156","27/32","20/83","10/121","114/199","67/94","55/97","34/64","33/66")

# Random-effects logistic model, by direct integration over the logit.
fit <- function(rows, step=0.04) {
  events <- as.numeric(sub("/.*","",rows))
  n <- as.numeric(sub(".*/","",rows))
  z <- seq(-24,24,by=step)
  likelihood <- vapply(plogis(z), function(p) dbinom(events,n,p), numeric(length(n)))
  objective <- function(theta) {
    masses <- dnorm(z,theta[1],exp(theta[2]))*step
    -sum(log(drop(likelihood %*% masses)))
  }
  opt <- optim(c(0,0),objective,method="BFGS",control=list(reltol=1e-12))
  stopifnot(opt$convergence==0)
  c(total=sum(n), rate=plogis(opt$par[1]), tau2=exp(2*opt$par[2]))
}
fixed <- late
fixed["ref71"] <- "46/126"
rows <- list("with both reports"=late,
             "without reference 71"=late[names(late)!="ref71"],
             "without reference 79"=late[names(late)!="ref79"],
             "with 126 patients in reference 71"=fixed)
out <- sapply(rows,fit)
# The figure prints 3713 patients, 0.63 and tau squared 2.5779.
stopifnot(out["total",1]==3713, round(out["rate",1],2)==0.63, abs(out["tau2",1]-2.5779) < 1e-3,
          max(abs(out-sapply(rows,fit,step=0.02))) < 1e-4)
cat("Pooled rate of abnormal scans at 12-24 months\n")
cat(sprintf("  %s: %.1f%%\n",names(rows),100*out["rate",]),sep="")
