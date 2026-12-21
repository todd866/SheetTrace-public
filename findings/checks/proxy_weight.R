# Independent check from the displayed contingency tables.
cells <- rbind(Cao=c(3,14,1,84),Chen=c(4,109,1,160),Mei=c(69,63,14,77),
               Wang=c(1,18,2,86),Yan=c(3,105,1,84),Zhou=c(5,49,3,134))
check <- function(x) {
    effects <- log(x[,1]*x[,4]/(x[,2]*x[,3]))
    w <- 1/rowSums(1/x)
    print(round(100*w/sum(w),1))
    exp(weighted.mean(effects,w)+c(0,-1.96,1.96)/sqrt(sum(w)))
}
full <- check(cells)
omit <- check(cells[-c(3,6),])
print(rbind(full,omit))
stopifnot(all(round(full,2)==c(5.58,3.27,9.54)),all(round(omit,2)==c(5.03,1.58,15.99)))
