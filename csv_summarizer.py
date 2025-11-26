#!/usr/bin/env python3
"""
CSV Summarizer - Data Quality & Advanced Filtering Edition
Features: Data quality checks, duplicate filtering, value-based filtering, previews
"""

import sys
import argparse
from datetime import datetime, date
import json

try:
    from google.cloud import bigquery
    from google.oauth2 import service_account
except ImportError:  # pragma: no cover - optional dependency
    bigquery = None
    service_account = None


def read_csv_manual(file_path, delimiter=',', encoding='utf-8'):
    """Read CSV file manually"""
    data = []
    try:
        with open(file_path, 'r', encoding=encoding) as f:
            lines = f.readlines()
            if not lines:
                return []
            
            headers = [h.strip() for h in lines[0].strip().split(delimiter)]
            
            for line in lines[1:]:
                if not line.strip():
                    continue
                values = [v.strip() for v in line.strip().split(delimiter)]
                if len(values) == len(headers):
                    row_dict = dict(zip(headers, values))
                    data.append(row_dict)
        
        return data
    except FileNotFoundError:
        print(f"ERROR: File '{file_path}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR reading file: {e}")
        sys.exit(1)


def load_bigquery_table(table_id, where=None, limit=None, project=None,
                        credentials_path=None, location=None):
    """
    Load data from a BigQuery table.
    Returns data as list of dicts compatible with CSV workflow.
    """
    if bigquery is None:
        print("ERROR: google-cloud-bigquery is not installed. Run 'pip install google-cloud-bigquery'.")
        sys.exit(1)

    client_kwargs = {}

    if credentials_path:
        if service_account is None:
            print("ERROR: google-auth is required for service account authentication. Run 'pip install google-auth'.")
            sys.exit(1)
        try:
            creds = service_account.Credentials.from_service_account_file(credentials_path)
        except Exception as exc:
            print(f"ERROR: Failed to load credentials: {exc}")
            sys.exit(1)
        client_kwargs['credentials'] = creds
        if not project:
            project = creds.project_id

    if project:
        client_kwargs['project'] = project

    try:
        client = bigquery.Client(**client_kwargs)
    except Exception as exc:
        print(f"ERROR: Unable to initialize BigQuery client: {exc}")
        sys.exit(1)

    base_query = f"SELECT * FROM `{table_id}`"
    if where:
        base_query += f" WHERE {where}"
    if limit:
        base_query += f" LIMIT {limit}"

    print(f"[BigQuery] Executing query: {base_query}")

    try:
        job = client.query(base_query, location=location)
        result = job.result()
    except Exception as exc:
        print(f"[BigQuery] Query failed: {exc}")
        sys.exit(1)

    schema_fields = job.schema or result.schema
    field_names = [field.name for field in schema_fields]
    data = []

    if result.total_rows is not None:
        print(f"[BigQuery] Retrieved {result.total_rows} rows (before client-side limit).")

    for row in result:
        row_dict = {}
        for name in field_names:
            value = row[name]
            if value is None:
                row_dict[name] = ''
            elif isinstance(value, (datetime, date)):
                row_dict[name] = value.isoformat()
            else:
                row_dict[name] = str(value)
        data.append(row_dict)

    if not data and not limit:
        print("⚠️ Query returned no rows. Consider updating --bigquery-where or --bigquery-limit.")

    return data


def comprehensive_data_quality_report(data):
    """
    Generate comprehensive data quality report
    Returns: dictionary with quality metrics
    """
    if not data:
        return None
    
    total_rows = len(data)
    columns = list(data[0].keys())
    
    quality_report = {
        'total_rows': total_rows,
        'total_columns': len(columns),
        'duplicate_rows': 0,
        'empty_rows': 0,
        'columns_with_issues': [],
        'missing_data_summary': {},
        'data_types': {},
        'recommendations': []
    }
    
    # 1. Check for duplicate rows
    row_strings = [str(sorted(row.items())) for row in data]
    unique_rows = len(set(row_strings))
    duplicate_count = total_rows - unique_rows
    quality_report['duplicate_rows'] = duplicate_count
    
    # 2. Check for empty rows
    empty_rows = sum(1 for row in data if all(not v or v.strip() == '' for v in row.values()))
    quality_report['empty_rows'] = empty_rows
    
    # 3. Analyze each column
    for column in columns:
        values = [row[column] for row in data]
        
        # Missing values
        missing_count = sum(1 for v in values if not v or v.strip() == '')
        missing_percentage = (missing_count / total_rows) * 100
        
        quality_report['missing_data_summary'][column] = {
            'missing_count': missing_count,
            'missing_percentage': round(missing_percentage, 2)
        }
        
        # Check if numeric
        numeric_count = 0
        for val in values:
            try:
                float(val)
                numeric_count += 1
            except (ValueError, TypeError):
                pass
        
        if numeric_count > total_rows * 0.8:  # 80% numeric
            quality_report['data_types'][column] = 'numeric'
        elif numeric_count == 0:
            quality_report['data_types'][column] = 'text'
        else:
            quality_report['data_types'][column] = 'mixed'
            quality_report['columns_with_issues'].append({
                'column': column,
                'issue': 'Mixed data types',
                'severity': 'warning'
            })
        
        # High missing rate
        if missing_percentage > 50:
            quality_report['columns_with_issues'].append({
                'column': column,
                'issue': f'High missing rate ({missing_percentage:.1f}%)',
                'severity': 'high'
            })
        elif missing_percentage > 20:
            quality_report['columns_with_issues'].append({
                'column': column,
                'issue': f'Moderate missing rate ({missing_percentage:.1f}%)',
                'severity': 'medium'
            })
        
        # Check for constant values (all same)
        unique_values = set(v for v in values if v)
        if len(unique_values) == 1 and unique_values != {''}:
            quality_report['columns_with_issues'].append({
                'column': column,
                'issue': 'All values are identical',
                'severity': 'low'
            })
    
    # Generate recommendations
    if duplicate_count > 0:
        quality_report['recommendations'].append(
            f"Remove {duplicate_count} duplicate rows using --remove-duplicates"
        )
    
    if empty_rows > 0:
        quality_report['recommendations'].append(
            f"Consider removing {empty_rows} empty rows"
        )
    
    high_missing_cols = [
        item['column'] for item in quality_report['columns_with_issues'] 
        if 'High missing rate' in item['issue']
    ]
    if high_missing_cols:
        quality_report['recommendations'].append(
            f"Consider dropping columns with high missing rates: {', '.join(high_missing_cols)}"
        )
    
    mixed_type_cols = [col for col, dtype in quality_report['data_types'].items() if dtype == 'mixed']
    if mixed_type_cols:
        quality_report['recommendations'].append(
            f"Clean mixed data type columns: {', '.join(mixed_type_cols)}"
        )
    
    return quality_report


def print_quality_report(quality_report):
    """Print formatted data quality report"""
    print(f"\n{'='*70}")
    print("DATA QUALITY REPORT")
    print(f"{'='*70}\n")
    
    print("Overview:")
    print(f"   Total Rows: {quality_report['total_rows']}")
    print(f"   Total Columns: {quality_report['total_columns']}")
    print(f"   Duplicate Rows: {quality_report['duplicate_rows']}")
    print(f"   Empty Rows: {quality_report['empty_rows']}")
    
    # Missing data summary
    print("\nMissing Data Summary:")
    print(f"   {'Column':<20} {'Missing Count':<15} {'Percentage':<15}")
    print(f"   {'-'*50}")
    for col, info in quality_report['missing_data_summary'].items():
        status = ""
        if info['missing_percentage'] > 50:
            status = "HIGH"
        elif info['missing_percentage'] > 20:
            status = "MODERATE"
        elif info['missing_percentage'] > 0:
            status = "LOW"
        else:
            status = "NONE"
        
        print(f"   {col:<20} {info['missing_count']:<15} {info['missing_percentage']:.1f}%  {status}")
    
    # Data types
    print("\nData Types:")
    for col, dtype in quality_report['data_types'].items():
        print(f"   {col}: {dtype}")
    
    # Issues
    if quality_report['columns_with_issues']:
        print(f"\nIssues Found ({len(quality_report['columns_with_issues'])}):")
        
        # Group by severity
        high = [i for i in quality_report['columns_with_issues'] if i['severity'] == 'high']
        medium = [i for i in quality_report['columns_with_issues'] if i['severity'] == 'medium']
        low = [i for i in quality_report['columns_with_issues'] if i['severity'] == 'low']
        
        if high:
            print("\n   HIGH SEVERITY:")
            for issue in high:
                print(f"      - {issue['column']}: {issue['issue']}")
        
        if medium:
            print("\n   MEDIUM SEVERITY:")
            for issue in medium:
                print(f"      - {issue['column']}: {issue['issue']}")
        
        if low:
            print("\n   LOW SEVERITY:")
            for issue in low:
                print(f"      - {issue['column']}: {issue['issue']}")
    else:
        print("\nNo issues found. Data quality is good.")
    
    # Recommendations
    if quality_report['recommendations']:
        print("\nRecommendations:")
        for idx, rec in enumerate(quality_report['recommendations'], 1):
            print(f"   {idx}. {rec}")
    
    print(f"\n{'='*70}\n")


def remove_duplicates(data):
    """Remove duplicate rows from data"""
    seen = set()
    unique_data = []
    duplicate_count = 0
    
    for row in data:
        row_string = str(sorted(row.items()))
        if row_string not in seen:
            seen.add(row_string)
            unique_data.append(row)
        else:
            duplicate_count += 1
    
    print(f"Removed {duplicate_count} duplicate rows")
    print(f"Remaining rows: {len(unique_data)}")
    
    return unique_data


def filter_by_condition(data, column, operator, value):
    """
    Filter data based on condition
    Operators: ==, !=, >, <, >=, <=, contains, startswith, endswith
    """
    if not data:
        return []
    
    if column not in data[0].keys():
        print(f"ERROR: Column '{column}' not found!")
        return data
    
    filtered_data = []
    
    for row in data:
        cell_value = row[column]
        
        # Try to convert to numeric if needed
        try:
            cell_numeric = float(cell_value)
            value_numeric = float(value)
            is_numeric = True
        except (ValueError, TypeError):
            is_numeric = False
        
        # Apply operator
        match = False
        
        if is_numeric and operator in ['>', '<', '>=', '<=', '==', '!=']:
            if operator == '>':
                match = cell_numeric > value_numeric
            elif operator == '<':
                match = cell_numeric < value_numeric
            elif operator == '>=':
                match = cell_numeric >= value_numeric
            elif operator == '<=':
                match = cell_numeric <= value_numeric
            elif operator == '==':
                match = cell_numeric == value_numeric
            elif operator == '!=':
                match = cell_numeric != value_numeric
        else:
            # String operations
            cell_str = str(cell_value).lower()
            value_str = str(value).lower()
            
            if operator == '==':
                match = cell_str == value_str
            elif operator == '!=':
                match = cell_str != value_str
            elif operator == 'contains':
                match = value_str in cell_str
            elif operator == 'startswith':
                match = cell_str.startswith(value_str)
            elif operator == 'endswith':
                match = cell_str.endswith(value_str)
        
        if match:
            filtered_data.append(row)
    
    return filtered_data


def select_columns(data, columns):
    """Select only specific columns"""
    if not data or not columns:
        return data
    
    column_list = [c.strip() for c in columns]
    available_cols = set(data[0].keys())
    
    # Validate columns
    invalid_cols = [c for c in column_list if c not in available_cols]
    if invalid_cols:
        print(f"Warning: Invalid columns ignored: {', '.join(invalid_cols)}")
    
    valid_cols = [c for c in column_list if c in available_cols]
    
    if not valid_cols:
        print("ERROR: No valid columns selected!")
        return data
    
    return [{k: row[k] for k in valid_cols} for row in data]


def preview_data(data, head=5, tail=0):
    """Display preview of data with better formatting"""
    if not data:
        print("ERROR: No data to preview")
        return
    
    print(f"\n{'='*70}")
    print("DATA PREVIEW")
    print(f"{'='*70}")
    
    headers = list(data[0].keys())
    col_widths = [min(max(len(str(h)), 10), 20) for h in headers]
    
    # Print header
    print("\n" + " | ".join(h[:w].ljust(w) for h, w in zip(headers, col_widths)))
    print("-" * (sum(col_widths) + 3 * (len(headers) - 1)))
    
    # Print head rows
    print(f"\nFirst {min(head, len(data))} rows:")
    for idx, row in enumerate(data[:head], 1):
        row_values = [str(row[h])[:w].ljust(w) for h, w in zip(headers, col_widths)]
        print(f"{idx:>3}. " + " | ".join(row_values))
    
    # Print tail rows
    if tail > 0 and len(data) > head:
        print(f"\n... ({len(data) - head - tail} rows omitted) ...")
        print(f"\nLast {min(tail, len(data))} rows:")
        for idx, row in enumerate(data[-tail:], len(data) - tail + 1):
            row_values = [str(row[h])[:w].ljust(w) for h, w in zip(headers, col_widths)]
            print(f"{idx:>3}. " + " | ".join(row_values))
    
    print(f"\n{'='*70}\n")


def save_filtered_data(data, output_path, delimiter=','):
    """Save filtered data to a new CSV file"""
    if not data:
        print("ERROR: No data to save")
        return
    
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            # Write header
            headers = list(data[0].keys())
            f.write(delimiter.join(headers) + '\n')
            
            # Write data
            for row in data:
                values = [str(row[h]) for h in headers]
                f.write(delimiter.join(values) + '\n')
        
        print(f"Filtered data saved to: {output_path}")
        print(f"Total rows saved: {len(data)}")
    except Exception as e:
        print(f"ERROR saving file: {e}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='CSV Summarizer - Data Quality & Advanced Filtering',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Data Quality Report
  python csv_tool.py data.csv --quality-report
  
  # Preview data
  python csv_tool.py data.csv --preview 10
  python csv_tool.py data.csv --preview 5 --tail 3
  
  # Remove duplicates
  python csv_tool.py data.csv --remove-duplicates --output clean_data.csv
  
  # Filter by value (Age > 30)
  python csv_tool.py data.csv --filter Age > 30 --preview 5
  
  # Filter by value (Salary >= 70000)
  python csv_tool.py data.csv --filter Salary ">=" 70000 --output high_salary.csv
  
  # Filter by text (Department == Engineering)
  python csv_tool.py data.csv --filter Department == Engineering --preview 10
  
  # Filter by text contains
  python csv_tool.py data.csv --filter City contains "New" --preview 5
  
  # Select specific columns
  python csv_tool.py data.csv --select Name,Age,Salary --preview 10
  
  # Combine operations
  python csv_tool.py data.csv --filter Age > 30 --select Name,Age,Salary --remove-duplicates --output filtered.csv --preview 5
  
  # Quality report with JSON export
  python csv_tool.py data.csv --quality-report --export-json report.json

Operators: ==, !=, >, <, >=, <=, contains, startswith, endswith
        """
    )
    
    parser.add_argument('file', nargs='?', type=str, help='Path to CSV file')
    parser.add_argument('--delimiter', type=str, default=',', help='CSV delimiter (default: comma)')
    parser.add_argument('--bigquery-table', type=str,
                        help='Full BigQuery table ID (project.dataset.table)')
    parser.add_argument('--bigquery-project', type=str,
                        help='GCP project to use for BigQuery (defaults to credentials project)')
    parser.add_argument('--bigquery-where', type=str,
                        help='SQL WHERE clause without the keyword (e.g., trip_distance > 10)')
    parser.add_argument('--bigquery-limit', type=int,
                        help='Limit number of rows returned from BigQuery (set 0 for no limit)')
    parser.add_argument('--bigquery-credentials', type=str,
                        help='Path to service account JSON file for BigQuery access')
    parser.add_argument('--bigquery-location', type=str,
                        help='Location/region for the query job (e.g., US, EU)')
    
    # Data Quality
    parser.add_argument('--quality-report', action='store_true', help='Generate comprehensive data quality report')
    parser.add_argument('--export-json', type=str, metavar='FILE', help='Export quality report as JSON')
    
    # Preview
    parser.add_argument('--preview', type=int, default=0, metavar='N', help='Show first N rows')
    parser.add_argument('--tail', type=int, default=0, metavar='N', help='Show last N rows')
    
    # Filtering
    parser.add_argument('--remove-duplicates', action='store_true', help='Remove duplicate rows')
    parser.add_argument('--filter', nargs=3, metavar=('COLUMN', 'OPERATOR', 'VALUE'), 
                       help='Filter rows by condition (e.g., Age > 30)')
    parser.add_argument('--select', type=str, metavar='COLUMNS', 
                       help='Select specific columns (comma-separated)')
    
    # Output
    parser.add_argument('--output', type=str, metavar='FILE', help='Save filtered data to new CSV file')
    
    parser.add_argument('--version', action='version', version='CSV Tool v3.0.0')
    
    args = parser.parse_args()
    
    if not args.file and not args.bigquery_table:
        parser.error("Please provide a CSV file or specify --bigquery-table.")
    
    if args.bigquery_table:
        limit_value = args.bigquery_limit
        if limit_value is None:
            limit_value = 10000
            print("ℹ️ No --bigquery-limit provided; defaulting to 10000 rows. "
                  "Set --bigquery-limit 0 to fetch all rows or another number to override.")
        elif limit_value <= 0:
            limit_value = None
        data = load_bigquery_table(
            table_id=args.bigquery_table,
            where=args.bigquery_where,
            limit=limit_value,
            project=args.bigquery_project,
            credentials_path=args.bigquery_credentials,
            location=args.bigquery_location
        )
        data_source = f"BigQuery table {args.bigquery_table}"
    else:
        print(f"\n📂 Reading file: {args.file}")
        data = read_csv_manual(args.file, delimiter=args.delimiter)
        data_source = f"CSV file {args.file}"
    
    if not data:
        print("ERROR: No data found in source")
        sys.exit(1)
    
    print(f"Loaded {len(data)} rows, {len(data[0].keys())} columns from {data_source}\n")
    
    # Generate quality report
    if args.quality_report:
        quality_report = comprehensive_data_quality_report(data)
        print_quality_report(quality_report)
        
        # Export to JSON if requested
        if args.export_json:
            with open(args.export_json, 'w', encoding='utf-8') as f:
                json.dump(quality_report, f, indent=2)
            print(f"Quality report saved to: {args.export_json}\n")
    
    # Apply filters and transformations
    original_count = len(data)
    
    # Remove duplicates
    if args.remove_duplicates:
        data = remove_duplicates(data)
        print()
    
    # Filter by condition
    if args.filter:
        column, operator, value = args.filter
        print(f"🔍 Applying filter: {column} {operator} {value}")
        data = filter_by_condition(data, column, operator, value)
        print(f"Filter applied: {len(data)}/{original_count} rows match\n")
    
    # Select columns
    if args.select:
        columns = [c.strip() for c in args.select.split(',')]
        print(f"Selecting columns: {', '.join(columns)}")
        data = select_columns(data, columns)
        print("Columns selected\n")
    
    # Preview
    if args.preview > 0 or args.tail > 0:
        preview_data(data, head=max(args.preview, 5), tail=args.tail)
    
    # Save to output file
    if args.output:
        save_filtered_data(data, args.output, delimiter=args.delimiter)
    
    # Final summary
    if args.filter or args.remove_duplicates or args.select:
        print("\nSummary:")
        print(f"   Original rows: {original_count}")
        print(f"   Final rows: {len(data)}")
        print(f"   Rows removed: {original_count - len(data)}")


if __name__ == '__main__':
    main()