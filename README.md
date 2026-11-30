# perf-bridge-RohitSharavan

**Name:** Rohit Sharavan

## Goal for the two weeks

Build a working performance-testing lab and learn to use it end to end:
script and run load tests with JMeter against the eShop app, observe the
app and its SQL Server databases while under load, measure front-end
performance with Lighthouse, and analyse the results with Python into
clear reports with findings and recommendations.

## Repository layout

| Folder        | Contents                                         |
|---------------|--------------------------------------------------|
| `scripts/`    | JMeter test plans (.jmx) and helper scripts      |
| `data/`       | Test data (CSV files for parameterisation)       |
| `results/`    | Raw run output (.jtl, logs) - **not committed**  |
| `reports/`    | Analysed results, charts, written reports        |
| `notes/`      | Daily notes and setup records                    |
| `tools/`      | Analysis tools (Python scripts, etc.)            |
| `apps/`       | Application under test / local app setup         |
| `lighthouse/` | Lighthouse configs; `lighthouse/runs/` is ignored |
