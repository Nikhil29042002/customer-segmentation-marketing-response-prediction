source("r_analysis/common.R")
library(cluster)
x <- scale(as.matrix(select(training,age,balance,has_personal_loan,has_housing_loan,previously_contacted)))
ids <- sample(seq_len(nrow(x)),2000)
distances <- dist(x[ids,])
results <- map_dfr(2:10,function(k){
 fit <- kmeans(x,centers=k,nstart=10,iter.max=150,algorithm="Lloyd")
 if(k==5){
  profiles <- training |> mutate(segment=fit$cluster) |> group_by(segment) |>
   summarise(records=n(),age=mean(age),balance=mean(balance),response=mean(y))
  write_csv(profiles,file.path(out,"numeric_profiles.csv"))
 }
 tibble(k=k,inertia=fit$tot.withinss,silhouette=mean(silhouette(fit$cluster[ids],distances)[,3]))
})
write_csv(results,file.path(out,"numeric_validation.csv"))
p <- ggplot(results,aes(k,silhouette))+geom_line()+geom_point()+theme_minimal()+
 labs(title="Independent numeric feature check")
ggsave(file.path(out,"silhouette.png"),p,width=7,height=4)
