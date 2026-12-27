# Power BI Dashboard

This folder contains the assets for the E-Commerce Sales Analytics report. The data pipeline creates the CSV sources and SQLite database; Power BI Desktop is used to create the `.pbix` report because the binary report format cannot be generated reliably from source control.

## Load the model

1. Run these commands from the project root:

   ```powershell
   .\.venv\Scripts\python.exe src\generate_sample_data.py
   .\.venv\Scripts\python.exe src\analyze_sales.py
   ```

2. Open Power BI Desktop.
3. Select **Get data -> Text/CSV** and load these files from `data/processed/`:
   - `fact_sales.csv`
   - `date_dimension.csv`
   - `monthly_kpis.csv`
   - `product_performance.csv`
   - `customer_segments.csv`
   - `geographic_performance.csv`
4. In **Model view**, set `fact_sales[order_date]` to Date and create the relationships described in [model.md](model.md).
5. Create a dedicated measures table with **Home -> Enter data**. Name the column `Name`, enter `Measures` in the first row, and name the table `ReportMeasures`. In the Fields pane, hide `ReportMeasures[Name]`. Select `ReportMeasures`, open [measures.dax](measures.dax), and create each measure through **Modeling -> New measure**. Hide technical columns such as `year_month` after validation.
6. Import [theme.json](theme.json) through **View -> Themes -> Browse for themes**.
7. Build the report pages from [report.md](report.md).

## Refresh workflow

Refresh the source data, rebuild SQLite and CSV outputs, and rerun tests with:

```powershell
.\.venv\Scripts\python.exe src\run_pipeline.py
```

Then open the `.pbix` file and select **Refresh**. Keep the report file outside the repository or commit it only when the team has agreed to store Power BI binaries in Git.

## Report deliverable

Save the finished report as `powerbi/ecommerce_sales_dashboard.pbix` locally. The repository intentionally does not contain a generated binary report; Power BI Desktop owns that artifact and the source-controlled files here make it reproducible.