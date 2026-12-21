# Independent likelihood-profile check for the laboratory comparison.
x <- c(1,0)
fit <- glm(cbind(c(16,25),c(18,111)) ~ x, family=binomial)
profile <- exp(c(coef(fit)[2],suppressMessages(confint(fit))[2,]))
print(profile)
stopifnot(all(round(profile,2)==c(3.95,1.77,8.85)))
