"""
Product Data Validation Tool

This script parses a product CSV file, validates each product against a set
of rules, and generates a summary report and a detailed validation file.

This task requires the 'pandas' library. To install it, run:
pip install pandas
"""

import pandas as pd
import os # To get the current working directory

# --- Step 1: Define Validation Rules ---

# Define the set of categories we accept
KNOWN_CATEGORIES = {'home_decor', 'jewelry', 'fashion'}
# Define columns that MUST have a value
REQUIRED_COLUMNS = ['id', 'name', 'category', 'price']


def validate_row(row):
    """
    Validates a single row (product) of a DataFrame.
    Returns a tuple: (is_valid, error_message)
    """
    errors = []
    
    # Rule 1: Check for missing required values
    for col in REQUIRED_COLUMNS:
        if pd.isnull(row.get(col)) or str(row.get(col)).strip() == "":
            errors.append(f"Missing required value for '{col}'")
    
    # Rule 2: Validate 'price'
    # We only run this if 'price' wasn't already missing
    if 'price' not in errors and not pd.isnull(row.get('price')):
        try:
            # Try to convert the price to a number (float)
            price = float(row['price'])
            
            # Rule 2a: Check if price is positive
            if price <= 0:
                errors.append(f"Price must be positive (got {price})")
        
        except (ValueError, TypeError):
            # This triggers if float() fails (e.g., for "abc")
            errors.append(f"Price is not a valid number (got '{row['price']}')")

    # Rule 3: Validate 'category'
    # Only run if 'category' wasn't already missing
    if 'category' not in errors and not pd.isnull(row.get('category')):
        if row['category'] not in KNOWN_CATEGORIES:
            errors.append(f"Invalid category '{row['category']}'. Must be one of: {KNOWN_CATEGORIES}")

    # Final decision
    if errors:
        return False, "; ".join(errors)  # Join all errors with a semicolon
    else:
        return True, ""


def main():
    """
    Main function to run the validation process.
    """
    input_file = 'product_data.csv'
    output_file = 'validation_report.csv'
    
    print(f"Starting data validation for '{input_file}'...")
    
    # --- Step 2: Read the CSV ---
    try:
        # We use 'str' for all columns to avoid pandas guessing types
        # This gives us full control over validation
        df = pd.read_csv(input_file, dtype='str')
    except FileNotFoundError:
        print(f"Error: Input file not found at '{input_file}'")
        print(f"Please make sure it's in the same directory: {os.getcwd()}")
        return
    except Exception as e:
        print(f"An error occurred while reading the file: {e}")
        return

    print(f"Successfully read {len(df)} products from file.")
    
    # --- Step 3 & 4: Apply Validation ---
    
    # We use .apply() to run our `validate_row` function on every row.
    # axis=1 means "apply to rows, not columns"
    # result_type='expand' splits the (True, "") tuple into two new columns
    print("Validating data...")
    validation_results = df.apply(validate_row, axis=1, result_type='expand')
    
    # Assign the results to new columns in our DataFrame
    df[['is_valid', 'errors']] = validation_results
    
    print("Validation complete.")

    # --- Step 5: Generate Reports ---
    
    # 5a: Generate Summary Report (to console)
    total_rows = len(df)
    valid_rows_count = df['is_valid'].sum()
    invalid_rows_count = total_rows - valid_rows_count
    
    print("\n--- DATA VALIDATION SUMMARY ---")
    print(f"Total Products Processed: {total_rows}")
    print(f"Valid Products: {valid_rows_count}")
    print(f"Invalid Products: {invalid_rows_count}")
    
    if invalid_rows_count > 0:
        print("\n--- Invalid Products Summary ---")
        # Show the key info for just the invalid rows
        invalid_df = df[df['is_valid'] == False]
        print(invalid_df[['id', 'name', 'errors']])

    # 5b: Generate Detailed Report (to new CSV file)
    try:
        df.to_csv(output_file, index=False, encoding='utf-8')
        print(f"\nSuccessfully saved detailed report to: {output_file}")
    except Exception as e:
        print(f"\nError: Could not save report file. {e}")


if __name__ == "__main__":
    main()