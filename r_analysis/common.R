library(tidyverse)
set.seed(42)
out <- "reports/r_analysis"
dir.create(out, recursive=TRUE, showWarnings=FALSE)
bank <- read_csv("data/processed/bank.csv", show_col_types=FALSE)
stopifnot(nrow(bank)==45211, all(bank$y %in% 0:1))
train_end <- floor(nrow(bank)*.7)
training <- bank[seq_len(train_end),]
validation <- bank[(train_end+1):floor(nrow(bank)*.85),]
