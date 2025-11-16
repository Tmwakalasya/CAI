# File: src/preprocessing/cleaner.py

import csv
from pathlib import Path

def load_valid_products(product_file_path: Path) -> set:
    """
    Loads product names from products.csv and returns a standardized (lowercase) set
    for fast validation lookup.
    """
    valid_products = set()
    try:
        with open(product_file_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get('product_name'):
                    valid_products.add(row['product_name'].lower())
        return valid_products
    except FileNotFoundError:
        print(f"Error: Product file not found at {product_file_path}")
        return set()

def preprocess_transactions(transactions_list: list, valid_products: set):
    """
    Reads a list of raw transaction strings, cleans the data based on assignment rules,
    and collects statistics for a report.
    """
    stats = {
        'total_transactions_before': 0,
        'empty_transactions_removed': 0,
        'single_item_transactions_removed': 0,
        'duplicate_items_removed': 0,
        'invalid_items_removed': 0,
        'transactions_after': 0,
        'total_items_after': 0,
    }

    cleaned_transactions_list = []

    for raw_items in transactions_list:
        stats['total_transactions_before'] += 1

        # 1. Handle Empty Transactions
        if not raw_items or raw_items.strip() == '""' or raw_items.strip() == '':
            stats['empty_transactions_removed'] += 1
            continue

        items = raw_items.split(',')
        processed_items = set() # Use a set to handle duplicates automatically

        for item in items:
            # 4. Product Name Standardization (case and whitespace)
            cleaned_item = item.strip().lower()

            if not cleaned_item:
                continue # Skip empty strings

            # 5. Invalid Product ID Handling
            if cleaned_item in valid_products:
                processed_items.add(cleaned_item)
            else:
                stats['invalid_items_removed'] += 1

        standardized_items_list = [i.strip().lower() for i in items if i.strip()]
        if len(standardized_items_list) > len(processed_items):
            stats['duplicate_items_removed'] += (len(standardized_items_list) - len(processed_items))

        # 2. Single-Item Transaction Handling (after cleaning)
        if len(processed_items) < 2:
            if len(processed_items) == 1:
                stats['single_item_transactions_removed'] += 1
            elif len(processed_items) == 0 and len(standardized_items_list) > 0:
                stats['empty_transactions_removed'] += 1
            continue

        final_item_list = sorted(list(processed_items))
        cleaned_transactions_list.append(final_item_list)
        stats['transactions_after'] += 1
        stats['total_items_after'] += len(final_item_list)

    return cleaned_transactions_list, stats

def generate_report(stats: dict, unique_products_after: int) -> str:
    """
    [cite_start]Formats the statistics into the required report string [cite: 61-83].
    """
    report = "--- Preprocessing Report ---\n\n"
    report += "Before Cleaning:\n"
    report += f"  Total transactions: {stats['total_transactions_before']}\n"
    report += "---------------------\n"
    report += "Issues Detected:\n"
    report += f"  Empty transactions: {stats['empty_transactions_removed']}\n"
    report += f"  Single-item transactions: {stats['single_item_transactions_removed']}\n"
    report += f"  Duplicate items found: {stats['duplicate_items_removed']} instances\n"
    report += f"  Invalid items found: {stats['invalid_items_removed']} instances\n\n"

    report += "After Cleaning:\n"
    report += f"  Valid transactions: {stats['transactions_after']}\n"
    report += f"  Total items: {stats['total_items_after']}\n"
    report += f"  Unique products: {unique_products_after}\n"

    return report

def run_preprocessing(raw_transactions: list, product_file_path: Path):
    """
    Main function to run the complete preprocessing pipeline.
    """
    valid_products_set = load_valid_products(product_file_path)

    if not valid_products_set:
        return "Error: Could not load products.csv.", [], set()

    cleaned_transactions, report_stats = preprocess_transactions(
        raw_transactions, valid_products_set
    )

    all_items = set()
    for transaction in cleaned_transactions:
        all_items.update(transaction)
    unique_products_count = len(all_items)

    report_str = generate_report(report_stats, unique_products_count)

    # Convert list of lists to list of frozensets for mining
    cleaned_transactions_sets = [frozenset(t) for t in cleaned_transactions]

    return report_str, cleaned_transactions_sets, all_items