# CSV Summarizer - Data Quality & Filtering Tool

A powerful Python CLI tool for analyzing CSV files, checking data quality, filtering data, and generating reports.

## 📁 Project Files
- `csv_summarizer.py` - Main Python script
- `test_data.csv` - Sample CSV file for testing
- `README.md` - This file

---

## 🚀 Quick Start

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 3. Run basic quality report
python csv_summarizer.py test_data.csv --quality-report
```

---

## ☁️ Connect to BigQuery (NYC Taxi Trips)

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
2. **Enable BigQuery and create credentials**
   - In Google Cloud Console enable the *BigQuery API* for your project.
   - Create a service account with `BigQuery Data Viewer` **and** `BigQuery Job User` roles (jobs.create permission is required to run queries).
   - Download the JSON key file or run `gcloud auth application-default login`.
3. **Set credentials for the CLI session**
   ```bash
   # Option A: use environment variable
   set GOOGLE_APPLICATION_CREDENTIALS=D:\keys\my-sa.json   # PowerShell
   export GOOGLE_APPLICATION_CREDENTIALS=~/keys/my-sa.json # macOS/Linux

   # Option B: pass the JSON path directly
   python csv_summarizer.py --bigquery-credentials D:\keys\my-sa.json ...
   ```
4. **Query the NYC Taxi Trips public dataset**
   ```bash
   python csv_summarizer.py ^
     --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 ^
     --bigquery-where "pickup_datetime BETWEEN '2019-01-01' AND '2019-01-07'" ^
     --bigquery-limit 5000 ^
     --bigquery-location US ^
     --quality-report --preview 5
   ```

   Tips:
   - If you omit `--bigquery-limit`, the tool defaults to 10,000 rows to keep downloads manageable.
   - Set `--bigquery-limit 0` to stream the entire table (be careful—NYC Taxi Trips has billions of rows).
   - Use `--bigquery-project my-project` when your dataset lives outside the default credentials project.
   - Set `--bigquery-location US` (or your dataset region) when accessing multi-region public data.
   - Some yearly tables (like `tlc_yellow_trips_2019`) are fully populated, while newer tables may still be empty; switch tables or adjust the date range if you get "No data found."
   - Combine with existing flags such as `--filter`, `--select`, and `--output cleaned.csv`.

---

## 🔟 Sample Commands

1. `python csv_summarizer.py test_data.csv --preview 10`
2. `python csv_summarizer.py test_data.csv --quality-report --export-json quality_report.json`
3. `python csv_summarizer.py test_data.csv --remove-duplicates --output deduped.csv`
4. `python csv_summarizer.py test_data.csv --filter Salary ">=" 90000 --select Name,Salary --preview 5`
5. `python csv_summarizer.py test_data.csv --filter Department == Engineering --filter Status == Active --output active_engineers.csv`
6. `python csv_summarizer.py test_data.csv --select Name,City --preview 3 --tail 3`
7. `python csv_summarizer.py --bigquery-table bigquery-public-data.samples.shakespeare --bigquery-limit 20 --preview 5`
8. `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-where "trip_distance > 5" --bigquery-limit 1000 --bigquery-location US --quality-report`
9. `python csv_summarizer.py test_data.csv --remove-duplicates --filter Age > 30 --select Name,Age,Department --output filtered.csv --preview 5`
10. `python csv_summarizer.py test_data.csv --filter City contains New --select Name,City --output ny_team.csv`

---

## ☁️ BigQuery Command Examples

1. `python csv_summarizer.py --bigquery-table bigquery-public-data.samples.shakespeare --bigquery-limit 50 --preview 10`
2. `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-where "trip_distance >= 3 AND fare_amount > 10" --bigquery-limit 2000 --bigquery-location US --quality-report`
3. `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-limit 10000 --remove-duplicates --filter payment_type == 1 --select vendor_id,trip_distance,total_amount --preview 5`
4. `python csv_summarizer.py --bigquery-table my-project.custom_dataset.fact_table --bigquery-project my-project --bigquery-location EU --bigquery-credentials D:\keys\custom-sa.json --bigquery-where "event_date BETWEEN '2024-09-01' AND '2024-09-07'" --preview 5`
5. `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_green_trips_2018 --bigquery-limit 5000 --filter trip_distance ">=" 2 --select pickup_datetime,dropoff_datetime,trip_distance --output green_sample.csv`

---

## 🚕 NYC Taxi BigQuery Usage Guide

Use `--bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019` (or another year) with the standard CLI flags to perform every action the CSV workflow supports:

| Feature | Example Command |
|---------|-----------------|
| Quality report | `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-limit 10000 --bigquery-location US --quality-report` |
| JSON export of quality report | `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-limit 5000 --quality-report --export-json taxi_quality.json` |
| Preview rows (head/tail) | `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-where "pickup_datetime BETWEEN '2019-05-01' AND '2019-05-02'" --bigquery-limit 200 --preview 10 --tail 5` |
| Remove duplicates | `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-limit 2000 --remove-duplicates --preview 5` |
| Numeric filter | `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-limit 5000 --filter trip_distance ">=" 5 --preview 5` |
| Text filter | `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --filter payment_type == 1 --bigquery-limit 3000 --preview 5` |
| Column selection | `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-limit 1000 --select vendor_id,passenger_count,trip_distance,total_amount --preview 5` |
| Combined filter + select + dedupe + save | `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-limit 20000 --remove-duplicates --filter total_amount ">=" 30 --select pickup_datetime,dropoff_datetime,trip_distance,total_amount --output nyc_long_trips.csv --preview 10` |
| Export filtered subset | `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --filter trip_distance ">=" 2 --filter passenger_count ">=" 3 --bigquery-limit 15000 --output group_trips.csv` |
| BigQuery + local filter chain | `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-limit 8000 --filter vendor_id == 2 --select pickup_location_id,dropoff_location_id,total_amount --quality-report --preview 8` |

Mix and match any other existing flags (`--delimiter`, `--tail`, `--export-json`, etc.)—they work the same whether the data comes from a CSV file or directly from BigQuery.

Popular NYC Taxi filters:
- `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-limit 8000 --filter trip_distance ">=" 10 --preview 5`
- `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-limit 8000 --filter passenger_count ">=" 4 --preview 5`
- `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-limit 8000 --filter payment_type == 2 --select pickup_datetime,total_amount --preview 5`
- `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-limit 8000 --filter fare_amount ">=" 50 --select vendor_id,trip_distance,fare_amount --preview 5`
- `python csv_summarizer.py --bigquery-table bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2019 --bigquery-limit 8000 --filter trip_distance ">=" 2 --filter passenger_count "!=" 1 --filter payment_type == 1 --preview 10`

---

## 📋 All Available Commands

### **Help & Version**

```bash
# Show help and all available options
python csv_summarizer.py --help

# Show version
python csv_summarizer.py --version
```

---

## 🔍 1. DATA QUALITY REPORT

### Basic Quality Report
```bash
python csv_summarizer.py test_data.csv --quality-report
```

**Shows:**
- Total rows and columns
- Duplicate rows count
- Empty rows count
- Missing data per column (with severity: 🔴 HIGH, 🟡 MODERATE, 🟢 LOW)
- Data type analysis (numeric, text, mixed)
- Issues grouped by severity
- Actionable recommendations

### Quality Report with JSON Export
```bash
python csv_summarizer.py test_data.csv --quality-report --export-json quality_report.json
```

---

## 👀 2. DATA PREVIEW

### Show First N Rows
```bash
# Show first 5 rows
python csv_summarizer.py test_data.csv --preview 5

# Show first 10 rows
python csv_summarizer.py test_data.csv --preview 10

# Show first 20 rows
python csv_summarizer.py test_data.csv --preview 20
```

### Show First & Last Rows
```bash
# First 5 and last 3 rows
python csv_summarizer.py test_data.csv --preview 5 --tail 3

# First 10 and last 5 rows
python csv_summarizer.py test_data.csv --preview 10 --tail 5
```

---

## 🧹 3. REMOVE DUPLICATES

### Remove Duplicates and Preview
```bash
python csv_summarizer.py test_data.csv --remove-duplicates --preview 10
```

### Remove Duplicates and Save to New File
```bash
python csv_summarizer.py test_data.csv --remove-duplicates --output clean_data.csv
```

### Remove Duplicates with Quality Report
```bash
python csv_summarizer.py test_data.csv --remove-duplicates --quality-report --output clean_data.csv
```

---

## 🔢 4. FILTER BY NUMERIC VALUES

### Greater Than (>)
```bash
# Age greater than 30
python csv_summarizer.py test_data.csv --filter Age > 30 --preview 10

# Salary greater than 70000
python csv_summarizer.py test_data.csv --filter Salary > 70000 --preview 10

# Age greater than 35
python csv_summarizer.py test_data.csv --filter Age > 35 --preview 5
```

### Less Than (<)
```bash
# Age less than 35
python csv_summarizer.py test_data.csv --filter Age < 35 --preview 10

# Salary less than 70000
python csv_summarizer.py test_data.csv --filter Salary < 70000 --preview 10
```

### Greater Than or Equal (>=)
```bash
# Age >= 30
python csv_summarizer.py test_data.csv --filter Age ">=" 30 --preview 10

# Salary >= 75000
python csv_summarizer.py test_data.csv --filter Salary ">=" 75000 --preview 10
```

### Less Than or Equal (<=)
```bash
# Age <= 40
python csv_summarizer.py test_data.csv --filter Age "<=" 40 --preview 10

# Salary <= 80000
python csv_summarizer.py test_data.csv --filter Salary "<=" 80000 --preview 10
```

### Equal To (==)
```bash
# Age exactly 30
python csv_summarizer.py test_data.csv --filter Age == 30 --preview 5

# Salary exactly 75000
python csv_summarizer.py test_data.csv --filter Salary == 75000 --preview 5
```

### Not Equal To (!=)
```bash
# Age not 30
python csv_summarizer.py test_data.csv --filter Age "!=" 30 --preview 10

# Salary not 75000
python csv_summarizer.py test_data.csv --filter Salary "!=" 75000 --preview 10
```

---

## 📝 5. FILTER BY TEXT VALUES

### Exact Match (==)
```bash
# Department is Engineering
python csv_summarizer.py test_data.csv --filter Department == Engineering --preview 10

# Department is Sales
python csv_summarizer.py test_data.csv --filter Department == Sales --preview 10

# Department is Marketing
python csv_summarizer.py test_data.csv --filter Department == Marketing --preview 10

# Status is Active
python csv_summarizer.py test_data.csv --filter Status == Active --preview 10

# Status is Inactive
python csv_summarizer.py test_data.csv --filter Status == Inactive --preview 5
```

### Not Equal (!=)
```bash
# Department is not Sales
python csv_summarizer.py test_data.csv --filter Department "!=" Sales --preview 10

# Status is not Inactive
python csv_summarizer.py test_data.csv --filter Status "!=" Inactive --preview 10
```

### Contains (substring search)
```bash
# City contains "New"
python csv_summarizer.py test_data.csv --filter City contains New --preview 10

# City contains "San"
python csv_summarizer.py test_data.csv --filter City contains San --preview 5

# Name contains "Smith"
python csv_summarizer.py test_data.csv --filter Name contains Smith --preview 5
```

### Starts With
```bash
# Name starts with "John"
python csv_summarizer.py test_data.csv --filter Name startswith John --preview 5

# City starts with "San"
python csv_summarizer.py test_data.csv --filter City startswith San --preview 5

# Name starts with "M"
python csv_summarizer.py test_data.csv --filter Name startswith M --preview 10
```

### Ends With
```bash
# City ends with "York"
python csv_summarizer.py test_data.csv --filter City endswith York --preview 5

# Name ends with "son"
python csv_summarizer.py test_data.csv --filter Name endswith son --preview 5

# Department ends with "ing"
python csv_summarizer.py test_data.csv --filter Department endswith ing --preview 10
```

---

## 📊 6. SELECT SPECIFIC COLUMNS

### Select Single Column
```bash
python csv_summarizer.py test_data.csv --select Name --preview 10
```

### Select Multiple Columns
```bash
# Select Name and Age
python csv_summarizer.py test_data.csv --select Name,Age --preview 10

# Select Name, Age, and Salary
python csv_summarizer.py test_data.csv --select Name,Age,Salary --preview 10

# Select all except one (manually list others)
python csv_summarizer.py test_data.csv --select Name,Age,Department,Salary,City --preview 10
```

---

## 🎯 7. COMBINED OPERATIONS

### Filter + Preview
```bash
# Engineers only
python csv_summarizer.py test_data.csv --filter Department == Engineering --preview 10

# High salary employees
python csv_summarizer.py test_data.csv --filter Salary > 70000 --preview 10

# Young employees
python csv_summarizer.py test_data.csv --filter Age < 30 --preview 10
```

### Filter + Select + Preview
```bash
# Engineers: show only Name, Age, Salary
python csv_summarizer.py test_data.csv --filter Department == Engineering --select Name,Age,Salary --preview 10

# High earners: show Name and Salary
python csv_summarizer.py test_data.csv --filter Salary > 75000 --select Name,Salary --preview 10

# Sales team: show Name, City
python csv_summarizer.py test_data.csv --filter Department == Sales --select Name,City --preview 10
```

### Filter + Save
```bash
# Save all Engineers to new file
python csv_summarizer.py test_data.csv --filter Department == Engineering --output engineers.csv

# Save high salary employees
python csv_summarizer.py test_data.csv --filter Salary > 75000 --output high_salary.csv

# Save employees in New York
python csv_summarizer.py test_data.csv --filter City contains New --output ny_employees.csv
```

### Remove Duplicates + Filter + Preview
```bash
python csv_summarizer.py test_data.csv --remove-duplicates --filter Age > 30 --preview 10

python csv_summarizer.py test_data.csv --remove-duplicates --filter Department == Engineering --preview 10
```

### Select + Filter + Save
```bash
# Engineers with high salary: save Name and Salary only
python csv_summarizer.py test_data.csv --filter Department == Engineering --select Name,Salary --output eng_salaries.csv

# Active employees in Sales: save to file
python csv_summarizer.py test_data.csv --filter Department == Sales --filter Status == Active --select Name,City --output active_sales.csv
```

### Complete Workflow
```bash
# Full data cleaning pipeline
python csv_summarizer.py test_data.csv --remove-duplicates --filter Age > 30 --select Name,Age,Department,Salary --output cleaned_filtered.csv --preview 10

# Quality report + clean + filter + save
python csv_summarizer.py test_data.csv --quality-report --remove-duplicates --filter Salary > 70000 --output high_performers.csv
```

---

## 💡 8. REAL-WORLD EXAMPLES

### Example 1: Find High-Paid Engineers
```bash
# Step 1: Filter Engineers
python csv_summarizer.py test_data.csv --filter Department == Engineering --output engineers.csv

# Step 2: Filter high salary from engineers
python csv_summarizer.py engineers.csv --filter Salary > 75000 --preview 10 --output high_paid_engineers.csv
```

### Example 2: Data Quality Check and Clean
```bash
# Step 1: Check quality
python csv_summarizer.py test_data.csv --quality-report

# Step 2: Remove duplicates
python csv_summarizer.py test_data.csv --remove-duplicates --output step1_clean.csv

# Step 3: Verify quality improved
python csv_summarizer.py step1_clean.csv --quality-report
```

### Example 3: Department-wise Analysis
```bash
# Engineering department
python csv_summarizer.py test_data.csv --filter Department == Engineering --output engineering_dept.csv --preview 10

# Sales department
python csv_summarizer.py test_data.csv --filter Department == Sales --output sales_dept.csv --preview 10

# Marketing department
python csv_summarizer.py test_data.csv --filter Department == Marketing --output marketing_dept.csv --preview 10
```

### Example 4: Age Group Analysis
```bash
# Young employees (under 30)
python csv_summarizer.py test_data.csv --filter Age < 30 --output young_employees.csv --preview 10

# Mid-career (30-40)
python csv_summarizer.py test_data.csv --filter Age ">=" 30 --output temp.csv
python csv_summarizer.py temp.csv --filter Age "<=" 40 --output mid_career.csv --preview 10

# Senior employees (over 40)
python csv_summarizer.py test_data.csv --filter Age > 40 --output senior_employees.csv --preview 10
```

### Example 5: Location-based Analysis
```bash
# New York employees
python csv_summarizer.py test_data.csv --filter City contains New --preview 10

# California offices (San Francisco, San Diego)
python csv_summarizer.py test_data.csv --filter City contains San --preview 10

# East coast cities
python csv_summarizer.py test_data.csv --filter City contains Boston --output boston.csv
python csv_summarizer.py test_data.csv --filter City contains Miami --output miami.csv
```

---

## 📖 9. OPERATOR REFERENCE TABLE

| Operator | Works With | Description | Example Command |
|----------|-----------|-------------|-----------------|
| `>` | Numbers | Greater than | `--filter Age > 30` |
| `<` | Numbers | Less than | `--filter Salary < 70000` |
| `>=` | Numbers | Greater or equal | `--filter Age ">=" 35` |
| `<=` | Numbers | Less or equal | `--filter Salary "<=" 80000` |
| `==` | Both | Equals | `--filter Department == Sales` |
| `!=` | Both | Not equals | `--filter Status "!=" Inactive` |
| `contains` | Text | Has substring | `--filter City contains New` |
| `startswith` | Text | Begins with | `--filter Name startswith J` |
| `endswith` | Text | Ends with | `--filter City endswith York` |

---

## ⚠️ 10. IMPORTANT NOTES

### Using Special Operators
When using `>=`, `<=`, or `!=`, wrap them in quotes:
```bash
# ✅ Correct
python csv_summarizer.py test_data.csv --filter Age ">=" 30

# ❌ Wrong (shell interprets the symbol)
python csv_summarizer.py test_data.csv --filter Age >= 30
```

### Case Sensitivity
- Column names are case-sensitive: `Age` ≠ `age`
- Text filtering is case-insensitive: `Engineering` = `engineering`

### Check Column Names First
```bash
# Preview to see exact column names
python csv_summarizer.py test_data.csv --preview 2
```

---

## 🎓 11. LEARNING EXERCISES

### Exercise 1: Basic Quality Check
```bash
# 1. Generate quality report
python csv_summarizer.py test_data.csv --quality-report

# 2. Preview the data
python csv_summarizer.py test_data.csv --preview 10

# 3. Remove duplicates and check again
python csv_summarizer.py test_data.csv --remove-duplicates --quality-report --output clean.csv
```

### Exercise 2: Department Analysis
```bash
# 1. Count Engineering employees
python csv_summarizer.py test_data.csv --filter Department == Engineering --preview 100

# 2. Find average salary range (manually from preview)
python csv_summarizer.py test_data.csv --filter Department == Engineering --select Name,Salary --preview 100

# 3. Save to file
python csv_summarizer.py test_data.csv --filter Department == Engineering --output engineering_team.csv
```

### Exercise 3: High Performers
```bash
# 1. Find employees with salary > 75000
python csv_summarizer.py test_data.csv --filter Salary > 75000 --preview 10

# 2. From high earners, get only Engineers
python csv_summarizer.py test_data.csv --filter Salary > 75000 --output high_earners.csv
python csv_summarizer.py high_earners.csv --filter Department == Engineering --preview 10

# 3. Save final list with selected columns
python csv_summarizer.py high_earners.csv --filter Department == Engineering --select Name,Age,Salary --output top_engineers.csv
```

---

## 🐛 12. TROUBLESHOOTING

### Error: "Column not found"
**Solution:** Check exact column name (case-sensitive)
```bash
python csv_summarizer.py test_data.csv --preview 2
```

### Error: Filter not working
**Solution:** Use quotes for special operators
```bash
python csv_summarizer.py test_data.csv --filter Age ">=" 30
```

### Error: No data to preview
**Solution:** Your filter might be too restrictive
```bash
# Check total rows first
python csv_summarizer.py test_data.csv --preview 5
```

---

## 📞 13. GETTING HELP

```bash
# Show all available commands
python csv_summarizer.py --help

# Show version
python csv_summarizer.py --version
```

---

## 🎯 14. QUICK REFERENCE CHEAT SHEET

```bash
# Quality Report
python csv_summarizer.py test_data.csv --quality-report

# Preview
python csv_summarizer.py test_data.csv --preview 10

# Remove Duplicates
python csv_summarizer.py test_data.csv --remove-duplicates --output clean.csv

# Filter Numbers
python csv_summarizer.py test_data.csv --filter Age > 30 --preview 10

# Filter Text
python csv_summarizer.py test_data.csv --filter Department == Engineering --preview 10

# Select Columns
python csv_summarizer.py test_data.csv --select Name,Age,Salary --preview 10

# Combined
python csv_summarizer.py test_data.csv --remove-duplicates --filter Age > 30 --select Name,Age,Salary --output result.csv --preview 10
```

---

## 📚 What You'll Learn

By completing this project, you'll master:

✅ File I/O operations  
✅ Data structures (lists, dictionaries, sets)  
✅ String manipulation and parsing  
✅ Control flow (if-else, loops)  
✅ Functions and modular code  
✅ Command-line argument parsing  
✅ Data quality analysis  
✅ Filtering and data transformation  
✅ Error handling  
✅ Python best practices  

---

**Happy Learning! 🚀**