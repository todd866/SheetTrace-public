# Independent numerical stress test using direct dispersion and bisection inversion.
n <- c(132,382,78,323,16764,254,364,816,215,83,1192,555,96,441583)
p <- c(34,38,25,48,55,38,42,45,35,22,40,36,30,10)/100
ft <- function(x,n) (asin(sqrt(x/(n+1)))+asin(sqrt((x+1)/(n+1))))/2
fit <- function(x){
  y <- ft(x,n)
  w <- 4*n+2
  Q <- sum(w*(y-weighted.mean(y,w))^2)
  tau <- max(0,(Q-13)/(sum(w)-sum(w^2)/sum(w)))
  u <- weighted.mean(y,1/(1/w+tau))
  m <- 1/mean(1/n)
  v <- uniroot(function(z) ft(z*m,m)-u,c(0,1),tol=1e-11)$root
  c(Q=Q,pooled=v)
}
print(fit(round(n*p)))
limits <- rbind(ceiling(n*(p-.01)),floor(n*(p+.01)))
stopifnot(all(limits[2,]>=limits[1,]))
extremes <- sapply(0:(2^14-1),function(i) fit(limits[cbind(1+as.integer(intToBits(i)[1:14]),1:14)]))
print(apply(extremes,1,range))
stopifnot(min(extremes[1,])>11943,min(extremes[2,])>.3013)
