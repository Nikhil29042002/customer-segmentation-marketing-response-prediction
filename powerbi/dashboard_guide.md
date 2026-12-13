[Open and verify the generated PBIP](opening.md) first. Use the steps below to build manually if Desktop opens a blank canvas.

# Desktop build guide

1. Run the full pipeline. In Power BI Desktop choose Transform data, Manage parameters, New parameter. Create Text parameter DataFolder with the absolute path to data\powerbi without a trailing slash.
2. Create a blank query named Bank. Paste power_query.m into Advanced Editor. Disable load for Bank. Create seven blank queries named Profiles, Campaign, Predictions, Simulation, Metrics, Importance and Segments. In each formula bar enter `= Bank[Profiles]` with the corresponding field name. Apply changes. Verify 45,211 profiles and campaigns, 6,782 predictions and 12 scenarios.
3. Remove automatic relationships. Explicitly select one-to-many even for currently unique fact keys. Use single direction from Segments[segment] to Profiles[segment], then Profiles[record_id] to Campaign[record_id] and Predictions[record_id]. Leave Simulation, Metrics and Importance disconnected. Do not expand predicted rows into campaign totals. Hide fact keys. Sort Profiles[month] by Profiles[month_number].
4. Use Modeling > New measure for each separate expression in dax_measures.txt. Format shares, improvements, rates, precision, recall, F1 and ROI as percentages, AUC and lift as decimals and monetary values as EUR. Historical cards assume EUR 2 per recorded call and EUR 100 per observed success. Update those two constants for other assumptions. Simulation charges once per selected record.
5. Import theme.json through View > Themes. Use 16:9 white pages, a navy heading, teal highlights and a left filter rail. Sync Profiles fields age_group, job, education, month, name and loan on the first three pages. Keep validation and test cards labelled as global. Use one row of cards and two aligned panels below.

## Executive Overview

Show Records, Subscriptions, Conversion Rate, Mean Balance and Campaign Contacts across the top. Plot month against Conversion Rate and Records in a combo chart. Place Historical Contribution EUR, Historical Cost EUR and Historical ROI in the right panel with a hypothetical label.

## Customer Segmentation

Use Profiles[name] on bars with Records and Conversion Rate. Add a matrix by name with Segment Share, Mean Balance, Personal Loan Share and Housing Share. Stack age_group by name with Records. Use Segments[action] in a separate global reference table with Segments[name].

## Predictive Analytics

Display Test AUC, Test Precision, Test Recall and Test F1. Show validation-only Metrics[model] against maximum roc_auc. Bin Predictions[probability] in 0.05 increments with Scored Records. Display Decile Response by decile ascending and Importance[auc_drop] by feature. The latter two global model panels based on Metrics and Importance are independent of profile filters.

## Marketing Strategy & ROI

Use single-select fraction and a strategy slicer. For comparison charts use strategy as axis with Estimated ROI and Simulated Rate. Disable strategy slicer interactions for these charts. Use single strategy cards for Estimated Profit, Conversion Improvement, Acquisition Cost and Conversion Lift. Plot Estimated Profit by fraction and strategy with fraction slicer interaction disabled. Avoid totals across overlapping scenarios. Label the page as historical simulation. Save locally as PBIX after checking the 20% Model row against the report.
