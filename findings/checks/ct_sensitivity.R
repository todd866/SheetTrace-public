early <- c("50/84","149/233","49/63","77/80","18/18","62/62","78/144","128/128","77/141","158/297","47/70","32/39","42/52",Mulet="72/135","81/209","65/105","45/78","78/100","196/225",Tarraso="200/325","41/80","40/83","21/62","54/64")
late <- c("44/190","24/347","6/84","140/233","17/36","48/63","60/64","178/270","18/18","41/41","45/62","56/144","47/57","13/25","96/256","68/105","49/91","30/31","30/47",Mulet="46/125","50/60","53/209","52/101","19/19","114/123",Tarraso="123/156","27/32","20/83","10/121","114/199","67/94","55/97","54/64","33/66")

# Figure S1 p. 15 in printed order. Direct integration over the logit.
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
scenarios <- function(rows, step) {
  rbind(both=fit(rows,step),
        omit_Mulet=fit(rows[names(rows)!="Mulet"],step),
        omit_Tarraso=fit(rows[names(rows)!="Tarraso"],step),
        omit_both=fit(rows[names(rows)==""],step))
}
results <- function(step) {
  fixed <- late
  fixed["Mulet"] <- "46/126"
  rbind(scenarios(early,step),scenarios(late,step), corrected=fit(fixed,step))
}
out <- results(0.04)
stopifnot(out[1,1]==2877,out[5,1]==3713,max(abs(out-results(0.02))) < 1e-4)
print(out)
