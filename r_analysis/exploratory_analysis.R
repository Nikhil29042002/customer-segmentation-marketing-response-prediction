source("r_analysis/common.R")
capture.output(summary(bank),file=file.path(out,"summary.txt"))
rates <- bank |> group_by(poutcome,financial_obligation_category) |>
 summarise(records=n(),conversion=mean(y),median_balance=median(balance),.groups="drop")
write_csv(rates,file.path(out,"behaviour.csv"))
plot <- ggplot(rates,aes(poutcome,conversion,fill=financial_obligation_category)) +
 geom_col(position="dodge") + theme_minimal() + labs(x="Previous result",y="Response share",fill="Loans")
ggsave(file.path(out,"history.png"),plot,width=8,height=5)
age <- ggplot(bank,aes(age,fill=factor(y))) + geom_histogram(binwidth=5) + theme_light()
ggsave(file.path(out,"age.png"),age,width=8,height=5)
