# Open the verified report

Double-click Marketing.pbip in Windows Explorer, keeping Marketing.Report and Marketing.SemanticModel beside it. The local project was saved with a refreshed cache. Executive Overview should show 5,289 subscriptions and 11.70% conversion.

After running the Python pipeline again, choose Home > Refresh, apply changes if prompted and save. On a fresh checkout, generate the eight CSVs first. In Transform data > Edit parameters set DataFolder to the full path of data/powerbi without a trailing slash. The local cache is excluded from Git.

On Marketing Strategy & ROI choose 0.20 and Model for 1,356 contacts, 65.78% simulated response and EUR 86,488 estimated profit. Clear strategy to compare all three strategies. Single-scenario cards require exactly one budget and one strategy.

Desktop saved the model as TMDL. Run python powerbi/validate.py for report checks and powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File powerbi/check_model.ps1 for a TMDL inventory. The optional build.py generator writes a separate draft under powerbi/generated. It is unnecessary for normal use.
