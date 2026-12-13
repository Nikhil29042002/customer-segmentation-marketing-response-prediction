packages <- c("tidyverse","ggplot2","cluster","pROC")
needed <- setdiff(packages, rownames(installed.packages()))
if (length(needed)) install.packages(needed, repos="https://cloud.r-project.org")
stopifnot(all(vapply(packages, requireNamespace, logical(1), quietly=TRUE)))
