import csv
import os
from datetime import datetime

FILE_NAME = "expenses.csv"
HEADERS = ["ID", "Date", "Category", "Amount", "Description"]
CATEGORIES = [
    "Food",
    "Transport",
    "Utilities",
    "Entertainment",
    "Shopping",
    "Healthcare",
    "Other",
]


def init_file():
    """Create the CSV file with headers if it does not already exist."""
    if not os.path.exists(FILE_NAME):
        with open(FILE_NAME, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(HEADERS)


def get_valid_date():
    """Prompt for a valid YYYY-MM-DD date (not in the future); blank defaults to today."""
    while True:
        date_str = input(
            "Enter date (YYYY-MM-DD) [Leave blank for today]: "
        ).strip()
        if not date_str:
            return datetime.today().strftime("%Y-%m-%d")
        try:
            parsed_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            if parsed_date > datetime.today().date():
                print("Error: Future dates are not allowed.")
                continue
            return date_str
        except ValueError:
            print("Error: Invalid date format or calendar date. Use YYYY-MM-DD.")


def get_valid_category():
    """Prompt for a category from the allowed list."""
    print("Available categories:", ", ".join(CATEGORIES))
    while True:
        category = input("Enter category: ").strip().title()
        if category in CATEGORIES:
            return category
        print(f"Error: Invalid category. Choose from: {', '.join(CATEGORIES)}")


def get_valid_amount():
    """Prompt for a positive numeric amount rounded to 2 decimal places."""
    while True:
        raw_amount = input("Enter amount: ").strip()
        try:
            amount = float(raw_amount)
            if amount <= 0:
                print("Error: Amount must be greater than zero.")
                continue
            return round(amount, 2)
        except ValueError:
            print("Error: Please enter a valid number (e.g., 150 or 49.75).")


def get_valid_description():
    """Prompt for a non-empty expense description."""
    while True:
        description = input("Enter description: ").strip()
        if description:
            return description
        print("Error: Description cannot be empty.")


def load_expenses():
    """Load and validate expense rows from the CSV file."""
    init_file()
    valid_records = []
    with open(FILE_NAME, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row_num, row in enumerate(reader, start=2):
            try:
                exp_id = int(row["ID"])
                exp_date = datetime.strptime(row["Date"].strip(), "%Y-%m-%d").strftime(
                    "%Y-%m-%d"
                )
                category = row["Category"].strip().title()
                amount = float(row["Amount"])
                description = row["Description"].strip()

                if amount <= 0 or not description:
                    raise ValueError("Invalid amount or empty description")

                valid_records.append(
                    {
                        "ID": exp_id,
                        "Date": exp_date,
                        "Category": category,
                        "Amount": amount,
                        "Description": description,
                    }
                )
            except (KeyError, TypeError, ValueError):
                print(f"Warning: Skipping malformed record on line {row_num}.")
    return valid_records


def add_expense():
    """Collect validated inputs and append a new expense to the CSV file."""
    records = load_expenses()
    next_id = max((rec["ID"] for rec in records), default=0) + 1

    date_val = get_valid_date()
    category_val = get_valid_category()
    amount_val = get_valid_amount()
    description_val = get_valid_description()

    with open(FILE_NAME, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            [next_id, date_val, category_val, f"{amount_val:.2f}", description_val]
        )

    print(f"Success: Expense #{next_id} added and saved to '{FILE_NAME}'.")


def display_table(records):
    """Print expense records in a clean aligned table."""
    if not records:
        print("No matching expense records found.")
        return

    print(
        f"\n{'ID':<4} {'Date':<12} {'Category':<15} {'Amount':>10}  {'Description'}"
    )
    print("-" * 68)
    for rec in records:
        print(
            f"{rec['ID']:<4} {rec['Date']:<12} {rec['Category']:<15} "
            f"{rec['Amount']:>10.2f}  {rec['Description']}"
        )


def view_all_expenses():
    """Display all stored expenses."""
    records = load_expenses()
    display_table(records)


def filter_expenses():
    """Filter expenses either by category or by YYYY-MM month."""
    records = load_expenses()
    if not records:
        print("No expenses recorded yet.")
        return

    print("\nFilter by:")
    print("1. Category")
    print("2. Month (YYYY-MM)")
    choice = input("Choose filter option (1-2): ").strip()

    if choice == "1":
        category = get_valid_category()
        filtered = [rec for rec in records if rec["Category"] == category]
        display_table(filtered)
    elif choice == "2":
        while True:
            month_str = input("Enter month (YYYY-MM): ").strip()
            try:
                datetime.strptime(month_str, "%Y-%m")
                break
            except ValueError:
                print("Error: Invalid month format. Use YYYY-MM (e.g., 2026-12).")
        filtered = [rec for rec in records if rec["Date"].startswith(month_str)]
        display_table(filtered)
    else:
        print("Invalid filter selection.")


def show_summary():
    """Calculate and display total spent, average, highest, lowest, and category totals."""
    records = load_expenses()
    if not records:
        print("No expenses available to generate a summary.")
        return

    amounts = [rec["Amount"] for rec in records]
    total_spent = sum(amounts)
    avg_expense = total_spent / len(amounts)
    highest_expense = max(records, key=lambda rec: rec["Amount"])
    lowest_expense = min(records, key=lambda rec: rec["Amount"])

    category_totals = {}
    for rec in records:
        cat = rec["Category"]
        category_totals[cat] = category_totals.get(cat, 0.0) + rec["Amount"]

    print("\n" + "=" * 45)
    print("EXPENSE SUMMARY REPORT")
    print("=" * 45)
    print(f"Total Transactions : {len(records)}")
    print(f"Total Spent        : {total_spent:.2f}")
    print(f"Average Expense    : {avg_expense:.2f}")
    print(
        f"Highest Expense    : {highest_expense['Amount']:.2f} "
        f"({highest_expense['Category']} - {highest_expense['Description']} on {highest_expense['Date']})"
    )
    print(
        f"Lowest Expense     : {lowest_expense['Amount']:.2f} "
        f"({lowest_expense['Category']} - {lowest_expense['Description']} on {lowest_expense['Date']})"
    )

    print("\nSpending by Category:")
    for cat, cat_total in sorted(
        category_totals.items(), key=lambda item: item[1], reverse=True
    ):
        share = (cat_total / total_spent) * 100
        print(f"  - {cat:<15}: {cat_total:>10.2f}  ({share:5.1f}%)")
    print("=" * 45)


def main():
    """Run the main menu loop."""
    init_file()
    while True:
        print("\n--- EXPENSE TRACKER MENU ---")
        print("1. Add Daily Expense")
        print("2. View All Expenses")
        print("3. Filter Expenses (Category / Month)")
        print("4. View Expense Summary")
        print("5. Exit")

        choice = input("Enter your choice (1-5): ").strip()
        if choice == "1":
            add_expense()
        elif choice == "2":
            view_all_expenses()
        elif choice == "3":
            filter_expenses()
        elif choice == "4":
            show_summary()
        elif choice == "5":
            print("Exiting Expense Tracker. Goodbye!")
            break
        else:
            print("Error: Invalid choice. Please select a number between 1 and 5.")


if __name__ == "__main__":
    main()