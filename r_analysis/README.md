# R checks on Windows

Install R for Windows from [CRAN](https://cran.r-project.org/bin/windows/base/). Add its bin directory to PATH and reopen PowerShell. From the project root after the Python run, execute

```powershell
Rscript r_analysis/install_packages.R
Rscript r_analysis/exploratory_analysis.R
Rscript r_analysis/statistical_analysis.R
Rscript r_analysis/customer_segmentation.R
```

Outputs go to reports/r_analysis. Logistic regression uses the validation period to protect the Python test evaluation. The numeric clustering specification checks sensitivity to feature selection. Cluster numbers are local to each fit.
From the project root run powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File r_analysis/run.ps1 to detect Rscript under Program Files and use the isolated .Rlib package directory.
