# Independent enumeration from the published aggregate counts.
bounds <- function(before, after, n, missing=0) {
  vals <- c()
  for (lost in 0:missing) {
    a <- before - lost
    if (a < 0 || a > n-missing) next
    for (both in 0:min(a, after)) {
      m <- matrix(c(both, a-both, after-both, n-missing-a-after+both), nrow=2)
      if (any(m<0)) next
      d <- m[1,2]+m[2,1]
      vals <- c(vals, if (d==0) 1 else binom.test(m[1,2], d, p=.5)$p.value)
    }
  }
  range(vals)
}
a <- rbind(c(8,3), c(7,13), c(2,6), c(1,8))
x <- t(apply(a,1,function(r) bounds(r[1],r[2],56)))
stopifnot(max(abs(x[,1]-c(1/16,1/32,1/8,1/64))) < 1e-14)
print(x)
b <- rbind(c(154,39),c(1,0),c(114,48),c(41,38),c(45,41))
for (n in c(189,251)) for (missing in c(0,11)) {
  y <- t(apply(b,1,function(r) bounds(r[1],r[2],n,missing)))
  stopifnot(y[1,2]<4e-15, y[2,1]==1, y[3,2]<9e-6,
            y[4,1]>=1/128-1e-14, y[5,1]>=1/64-1e-14)
  print(list(n=n,missing=missing,bounds=y))
}

# Different sets of people at each visit, a hypothetical sensitivity analysis.
example <- matrix(c(9,44,39,36),nrow=2)
stopifnot(sum(example)==128, sum(example[,1])+61==114, sum(example[1,])==48,
          189+178-sum(example)<=251,
          round(mcnemar.test(example,correct=FALSE)$p.value,2)==.58)
stopifnot(pchisq((42-1)^2/178,df=1,lower.tail=FALSE)<.003)
