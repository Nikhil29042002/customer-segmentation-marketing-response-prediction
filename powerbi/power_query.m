let
    Read = (file as text, types as list) as table =>
        let
            source = Csv.Document(File.Contents(DataFolder & "\" & file & ".csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
            headers = Table.PromoteHeaders(source, [PromoteAllScalars=true])
        in Table.TransformColumnTypes(headers, types, "en-US"),
    customer_profiles = Read("customer_profiles", {{"record_id", Int64.Type}, {"age", type number}, {"job", type text}, {"marital", type text}, {"education", type text}, {"default", type text}, {"balance", type number}, {"housing", type text}, {"loan", type text}, {"age_group", type text}, {"balance_category", type text}, {"has_personal_loan", type number}, {"has_housing_loan", type number}, {"total_loan_types", type number}, {"financial_obligation_category", type text}}),
    campaign_performance = Read("campaign_performance", {{"record_id", Int64.Type}, {"contact", type text}, {"day", type number}, {"month", type text}, {"duration", type number}, {"campaign", type number}, {"pdays", type number}, {"previous", type number}, {"poutcome", type text}, {"y", Int64.Type}, {"previously_contacted", type number}, {"previous_campaign_success", type number}, {"days_since_previous_contact", type number}, {"campaign_contact_group", type text}, {"month_number", Int64.Type}}),
    customer_segments = Read("customer_segments", {{"record_id", Int64.Type}, {"segment", Int64.Type}, {"name", type text}}),
    customer_predictions = Read("customer_predictions", {{"record_id", Int64.Type}, {"y", Int64.Type}, {"probability", type number}, {"predicted", Int64.Type}, {"decile", Int64.Type}}),
    marketing_simulation = Read("marketing_simulation", {{"strategy", type text}, {"fraction", type number}, {"random_low", type number}, {"random_high", type number}, {"targeted", type number}, {"conversions", type number}, {"rate", type number}, {"cost", type number}, {"contribution", type number}, {"profit", type number}, {"cpa", type number}, {"roi_pct", type number}, {"lift", type number}, {"improvement_pct", type number}}),
    model_metrics = Read("model_metrics", {{"model", type text}, {"train_auc", type number}, {"gap", type number}, {"accuracy", type number}, {"precision", type number}, {"recall", type number}, {"f1", type number}, {"roc_auc", type number}, {"average_precision", type number}, {"log_loss", type number}, {"brier", type number}, {"lift10", type number}, {"lift20", type number}, {"threshold", type number}, {"period", type text}}),
    feature_importance = Read("feature_importance", {{"feature", type text}, {"auc_drop", type number}, {"std", type number}}),
    cluster_profiles = Read("cluster_profiles", {{"segment", Int64.Type}, {"records", type number}, {"age", type number}, {"balance", type number}, {"personal", type number}, {"housing", type number}, {"prior_contact", type number}, {"prior_success", type number}, {"conversion", type number}, {"share", type number}, {"name", type text}, {"action", type text}, {"training_rate", type number}}),
    WithMonth = Table.ExpandTableColumn(Table.NestedJoin(customer_profiles, {"record_id"}, campaign_performance, {"record_id"}, "c"), "c", {"month","month_number"}),
    Profiles = Table.ExpandTableColumn(Table.NestedJoin(WithMonth, {"record_id"}, customer_segments, {"record_id"}, "s"), "s", {"segment","name"})
in
    [Profiles=Profiles, Campaign=campaign_performance, Predictions=customer_predictions, Simulation=marketing_simulation, Metrics=model_metrics, Importance=feature_importance, Segments=cluster_profiles]
