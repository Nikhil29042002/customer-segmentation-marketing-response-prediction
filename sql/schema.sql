DROP TABLE IF EXISTS marketing_simulation;
DROP TABLE IF EXISTS customer_predictions;
DROP TABLE IF EXISTS customer_segments;
DROP TABLE IF EXISTS campaign_performance;
DROP TABLE IF EXISTS customer_profiles;
CREATE TABLE customer_profiles (
 "record_id" INTEGER NOT NULL PRIMARY KEY,
 "age" INTEGER NOT NULL,
 "job" TEXT NOT NULL,
 "marital" TEXT NOT NULL,
 "education" TEXT NOT NULL,
 "default" TEXT NOT NULL,
 "balance" INTEGER NOT NULL,
 "housing" TEXT NOT NULL,
 "loan" TEXT NOT NULL,
 "age_group" TEXT NOT NULL,
 "balance_category" TEXT NOT NULL,
 "has_personal_loan" INTEGER NOT NULL,
 "has_housing_loan" INTEGER NOT NULL,
 "total_loan_types" INTEGER NOT NULL,
 "financial_obligation_category" TEXT NOT NULL
);
CREATE TABLE campaign_performance (
 "record_id" INTEGER NOT NULL PRIMARY KEY REFERENCES customer_profiles(record_id),
 "contact" TEXT NOT NULL,
 "day" INTEGER NOT NULL,
 "month" TEXT NOT NULL,
 "duration" INTEGER NOT NULL,
 "campaign" INTEGER NOT NULL,
 "pdays" INTEGER NOT NULL,
 "previous" INTEGER NOT NULL,
 "poutcome" TEXT NOT NULL,
 "y" INTEGER NOT NULL,
 "previously_contacted" INTEGER NOT NULL,
 "previous_campaign_success" INTEGER NOT NULL,
 "days_since_previous_contact" INTEGER NOT NULL,
 "campaign_contact_group" TEXT NOT NULL,
 "month_number" INTEGER NOT NULL
);
CREATE TABLE customer_segments (
 "record_id" INTEGER NOT NULL PRIMARY KEY REFERENCES customer_profiles(record_id),
 "segment" INTEGER NOT NULL,
 "name" TEXT NOT NULL
);
CREATE TABLE customer_predictions (
 "record_id" INTEGER NOT NULL PRIMARY KEY REFERENCES customer_profiles(record_id),
 "probability" REAL NOT NULL,
 "predicted" INTEGER NOT NULL,
 "decile" INTEGER NOT NULL
);
CREATE TABLE marketing_simulation (
 "strategy" TEXT NOT NULL,
 "fraction" REAL NOT NULL,
 "random_low" REAL NOT NULL,
 "random_high" REAL NOT NULL,
 "targeted" INTEGER NOT NULL,
 "conversions" REAL NOT NULL,
 "rate" REAL NOT NULL,
 "cost" REAL NOT NULL,
 "contribution" REAL NOT NULL,
 "profit" REAL NOT NULL,
 "cpa" REAL NOT NULL,
 "roi_pct" REAL NOT NULL,
 "lift" REAL NOT NULL,
 "improvement_pct" REAL NOT NULL,
 PRIMARY KEY(strategy,fraction)
);
CREATE INDEX ix_probability ON customer_predictions(probability);
CREATE INDEX ix_month ON campaign_performance(month_number);
CREATE INDEX ix_segment ON customer_segments(segment);
CREATE INDEX ix_job ON customer_profiles(job);
