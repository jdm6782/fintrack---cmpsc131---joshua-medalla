"""
FinTrack — Personal Budget & Expense Tracker
CMPSC 131 Final Project

# This program reads transactions from a text file, lets the user add new ones,
# tracks spending by category with budget limits, build a 12-month spending matrix,
# finds matching purchase/refund pairs using two pointers, searches dates using
# recursion, and saves/loads sessions and reports.
"""

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# ---------- Helper Functions ----------

def categorize_amount(amount: float) -> str:
    # check if money is going out or coming in
    if amount < 0:
        return "Expense"
    elif amount > 0:
        return "Income/Refund"
    else:
        return "Zero"


def is_over_budget(spent: float, limit: float) -> bool:
    # return TRUE if spending went past the monthly limit
    if spent > limit:
        return True
    else:
        return False


def get_tx_amount(tx) -> float:
    # helper function used to sort transactions by amount
    return tx.amount


def get_tx_date_key(tx) -> tuple:
    # turn MM/DD/YYYY into (YYYY, MM, DD) so dates sort in real calendar order
    parts = tx.date.strip().split("/")
    month = int(parts[0])
    day = int(parts[1])
    year = int(parts[2])
    return (year, month, day)


def date_to_tuple(date_str: str) -> tuple:
    # convert a date string MM/DD/YYYY into (year, month, day) numbers
    parts = date_str.strip().split("/")
    month = int(parts[0])
    day = int(parts[1])
    year = int(parts[2])
    return (year, month, day)


def get_valid_amount(prompt: str) -> float:
    """Repeatedly prompt until the user enters a valid float (indefinite loop)."""
    while True:
        raw = input(prompt).strip()
        try:
            amount = float(raw)
            return amount
        except ValueError:
            print("Invalid input. Please enter a number (example: -45.50 or 120.00).")


def get_valid_date(prompt: str) -> str:
    """Repeatedly prompt until the user enters a valid MM/DD/YYYY date."""
    while True:
        raw = input(prompt).strip()
        parts = raw.split("/")
        # check for 3 parts: MM, DD, YYYY
        if len(parts) == 3 and len(parts[0]) == 2 and len(parts[1]) == 2 and len(parts[2]) == 4:
            if parts[0].isdigit() and parts[1].isdigit() and parts[2].isdigit():
                month = int(parts[0])
                day = int(parts[1])
                if 1 <= month <= 12 and 1 <= day <= 31:
                    return raw
        print("Invalid date. Please use MM/DD/YYYY format (example: 01/15/2026).")


# ---------- Classes ----------

class Transaction:
    """Represents a single financial transaction."""

    # constructor function
    def __init__(self, date: str, description: str, category: str, amount: float):
        self.date = date                # "MM/DD/YYYY"
        self.description = description
        self.category = category
        self.amount = amount

    def to_line(self) -> str:
        """Return this transaction formatted back into a data-file line."""
        return f"{self.date},{self.description},{self.category},{self.amount:.2f}"

    def __str__(self) -> str:
        # formats the transaction into readable and clean aligned columns in a one-line summary
        return f"{self.date:<12} | {self.description:<22} | {self.category:<15} | ${self.amount:>9.2f}"


class BudgetTracker:
    """Holds all transactions and budget limits, and performs analysis."""

    # constructor function
    def __init__(self):
        self.transactions = []      # list of Transaction objects
        self.budget_limits = {}     # category (str) -> monthly limit (float)

    # ---------- Loading data ----------

    def load_from_file(self, filename: str) -> int:
        """Parse a comma-separated transaction file into Transaction objects."""
        count = 0
        # open file with 'with' statement so that it closes automatically when done
        with open(filename, "r") as file:
            everything = file.readlines()

        for line in everything:
            # clean up line and split at commas
            cleaned = line.strip()
            if cleaned != "":
                parts = cleaned.split(",")
                if len(parts) == 4:
                    date = parts[0].strip()
                    description = parts[1].strip()
                    category = parts[2].strip()
                    amount = float(parts[3].strip())

                    tx = Transaction(date, description, category, amount)
                    self.transactions.append(tx)
                    count = count + 1

        return count

    def add_transaction(self, date: str, description: str, category: str, amount: float) -> None:
        """Create and store a new Transaction."""
        tx = Transaction(date, description, category, amount)
        self.transactions.append(tx)

    def view_all_transactions(self) -> None:
        """Print all transactions in a readable table."""
        if len(self.transactions) == 0:
            print("No transactions found.")
            return

        print("\n--------------------------------------------------------------------")
        print(f"{'Date':<12} | {'Description':<22} | {'Category':<15} | {'Amount':>10}")
        print("--------------------------------------------------------------------")
        for tx in self.transactions:
            print(tx)
        print("--------------------------------------------------------------------")
        print(f"Total transactions: {len(self.transactions)}")

    # ---------- Category summary (dictionaries) ----------

    def category_totals(self) -> dict:
        """Return a dict of category -> total amount spent (negative = expense)."""
        totals = {}
        # loop over all transactions and add up amounts per category
        for tx in self.transactions:
            if tx.category not in totals:
                totals[tx.category] = 0.0
            totals[tx.category] = totals[tx.category] + tx.amount
        return totals

    def set_budget_limit(self, category: str, limit: float) -> None:
        """Set/update the monthly budget limit for a category."""
        self.budget_limits[category] = limit

    def count_active_months(self) -> int:
        """Count how many unique (year, month) pairs are in the transaction list."""
        months_seen = []
        for tx in self.transactions:
            y, m, d = date_to_tuple(tx.date)
            if (y, m) not in months_seen:
                months_seen.append((y, m))
        if len(months_seen) == 0:
            return 1
        return len(months_seen)

    def build_category_summary_text(self) -> str:
        """Build the category summary table as a string for printing and exporting."""
        if len(self.transactions) == 0:
            return "No transactions loaded yet."

        totals = self.category_totals()
        num_months = self.count_active_months()

        # sort category names in alphabetical order
        category_list = list(totals.keys())
        category_list.sort()

        lines = []
        lines.append("==================================================================================")
        lines.append(f"CATEGORY SUMMARY (Across {num_months} month(s))")
        lines.append("==================================================================================")
        lines.append(f"{'Category':<16} | {'Net Total':>11} | {'Avg/Mo Spent':>12} | {'Mo. Limit':>10} | {'Status'}")
        lines.append("----------------------------------------------------------------------------------")

        for category in category_list:
            net_total = totals[category]
            # expenses are negative, so make them positive to compare against budget limit
            if net_total < 0:
                total_spent = -net_total
            else:
                total_spent = 0.0

            avg_monthly = total_spent / num_months

            if category in self.budget_limits:
                limit = self.budget_limits[category]
                limit_text = f"${limit:>8.2f}"
                if limit > 0:
                    percent = (avg_monthly / limit) * 100
                else:
                    percent = 0.0

                if is_over_budget(avg_monthly, limit):
                    status = f"*** OVER BUDGET *** ({percent:.0f}%)"
                else:
                    status = f"OK ({percent:.0f}%)"
            else:
                limit_text = "No limit"
                status = categorize_amount(net_total)

            lines.append(f"{category:<16} | ${net_total:>10.2f} | ${avg_monthly:>11.2f} | {limit_text:>10} | {status}")

        lines.append("==================================================================================")
        return "\n".join(lines)

    def print_category_summary(self) -> None:
        """Print each category's total and flag categories over budget."""
        print("\n" + self.build_category_summary_text())

    # ---------- Monthly matrix (2D lists) ----------

    def build_monthly_matrix(self) -> tuple:
        """
        Build a 2D list: rows = sorted unique categories, columns = months 1-12.
        Returns (categories_list, matrix) where matrix[i][j] is the total
        for categories_list[i] in month j+1.
        """
        # get all unique category names and sort them
        categories = []
        for tx in self.transactions:
            if tx.category not in categories:
                categories.append(tx.category)
        categories.sort()

        # create 2D list filled with 0.0 (rows = categories, cols = 12 months)
        matrix = []
        for row in range(len(categories)):
            new_row = []
            for col in range(12):
                new_row.append(0.0)
            matrix.append(new_row)

        # fill the matrix cells with transaction amounts
        for tx in self.transactions:
            row_idx = categories.index(tx.category)
            parts = tx.date.split("/")
            month_num = int(parts[0])
            col_idx = month_num - 1
            matrix[row_idx][col_idx] = matrix[row_idx][col_idx] + tx.amount

        return (categories, matrix)

    def build_monthly_matrix_text(self) -> str:
        """Build the monthly matrix table as a formatted string."""
        categories, matrix = self.build_monthly_matrix()
        if len(categories) == 0:
            return "No transactions loaded yet."

        lines = []
        lines.append("==============================================================================================================================")
        lines.append("MONTHLY SPENDING MATRIX (Negative = Expense, Positive = Income/Refund)")
        lines.append("==============================================================================================================================")

        header = f"{'Category':<15} |"
        for month_name in MONTHS:
            header = header + f" {month_name:>8}"
        lines.append(header)
        lines.append("------------------------------------------------------------------------------------------------------------------------------")

        # outer loop goes down the rows (categories), inner loop goes across the 12 months
        for row in range(len(categories)):
            row_line = f"{categories[row]:<15} |"
            for col in range(12):
                row_line = row_line + f" {matrix[row][col]:>8.2f}"
            lines.append(row_line)

        lines.append("==============================================================================================================================")
        return "\n".join(lines)

    def print_monthly_matrix(self) -> None:
        """Print the monthly matrix as an aligned table with month headers."""
        print("\n" + self.build_monthly_matrix_text())

    # ---------- Two-pointer refund matching ----------

    def find_refund_matches(self) -> list:
        """
        Sort a COPY of self.transactions by amount, then use the two-pointer
        technique (one pointer at each end of the sorted list) to find pairs
        whose amounts sum to approximately 0 (a purchase and its refund).

        Do NOT use a nested loop / brute-force all-pairs search here.
        Return a list of (Transaction, Transaction) tuples.
        """
        # sort a copy of transactions from lowest (negative) to highest (positive)
        sorted_txs = sorted(self.transactions, key=get_tx_amount)

        matches = []
        # two pointers: left starts at smallest expense, right starts at largest refund
        left = 0
        right = len(sorted_txs) - 1

        while left < right:
            left_tx = sorted_txs[left]
            right_tx = sorted_txs[right]

            # stop if left is no longer negative or right is no longer positive
            if left_tx.amount >= 0 or right_tx.amount <= 0:
                break

            current_sum = left_tx.amount + right_tx.amount

            # check if sum is basically 0 (using 0.01 for decimal rounding)
            if abs(current_sum) <= 0.01:
                matches.append((left_tx, right_tx))
                left = left + 1
                right = right - 1
            elif current_sum < 0:
                # expense is too big, move left pointer up to smaller expense
                left = left + 1
            else:
                # refund is too big, move right pointer down to smaller refund
                right = right - 1

        return matches

        
    # ---------- Recursive binary search by date ----------

    def binary_search_helper(self, sorted_txs: list, target_tuple: tuple, low: int, high: int) -> int:
        # base case: search range is empty
        if low > high:
            return -1

        mid = (low + high) // 2
        mid_tuple = date_to_tuple(sorted_txs[mid].date)

        # base case: found matching date
        if mid_tuple == target_tuple:
            return mid
        # recursive case: search right half
        elif mid_tuple < target_tuple:
            return self.binary_search_helper(sorted_txs, target_tuple, mid + 1, high)
        # recursive case: search left half
        else:
            return self.binary_search_helper(sorted_txs, target_tuple, low, mid - 1)

    def find_transactions_by_date(self, target_date: str) -> list:
        """
        Sort a COPY of self.transactions by date, then use a recursive
        binary search to locate transactions on target_date.
        Return a list of matching Transaction objects.
        """
        if len(self.transactions) == 0:
            return []

        # sort copy chronologically by (year, month, day)
        sorted_txs = sorted(self.transactions, key=get_tx_date_key)
        target_tuple = date_to_tuple(target_date)

        # run recursive binary search helper
        found_idx = self.binary_search_helper(sorted_txs, target_tuple, 0, len(sorted_txs) - 1)

        if found_idx == -1:
            return []

        # check left and right neighbors in case multiple transactions happened on the same date
        results = []
        left_idx = found_idx
        while left_idx > 0 and date_to_tuple(sorted_txs[left_idx - 1].date) == target_tuple:
            left_idx = left_idx - 1

        right_idx = found_idx
        while right_idx < len(sorted_txs) - 1 and date_to_tuple(sorted_txs[right_idx + 1].date) == target_tuple:
            right_idx = right_idx + 1

        for i in range(left_idx, right_idx + 1):
            results.append(sorted_txs[i])

        return results

    # ---------- Export / save / load ----------

    def export_report(self, filename: str) -> None:
        """Write the category summary and monthly matrix to a text file."""
        with open(filename, "w") as out_file:
            out_file.write("FINTRACK PERSONAL BUDGET & EXPENSE REPORT\n\n")
            out_file.write(self.build_category_summary_text())
            out_file.write("\n\n")
            out_file.write(self.build_monthly_matrix_text())
            out_file.write("\n")

    def save_session(self, filename: str) -> None:
        """Write all transactions and budget limits to a save file."""
        # format:
        # LIMIT|category|amount
        # TX|date|description|category|amount
        with open(filename, "w") as out_file:
            for category, limit in self.budget_limits.items():
                out_file.write(f"LIMIT|{category}|{limit:.2f}\n")
            for tx in self.transactions:
                out_file.write(f"TX|{tx.date}|{tx.description}|{tx.category}|{tx.amount:.2f}\n")

    def load_session(self, filename: str) -> None:
        """Load transactions and budget limits from a save file."""
        loaded_txs = []
        loaded_limits = {}

        with open(filename, "r") as file:
            everything = file.readlines()

        for line in everything:
            parts = line.strip().split("|")

            # restore budget limits
            if len(parts) == 3 and parts[0] == "LIMIT":
                category = parts[1].strip()
                limit = float(parts[2].strip())
                loaded_limits[category] = limit

            # restore transactions
            elif len(parts) == 5 and parts[0] == "TX":
                tx = Transaction(
                    parts[1].strip(),
                    parts[2].strip(),
                    parts[3].strip(),
                    float(parts[4].strip())
                )
                loaded_txs.append(tx)

        self.transactions = loaded_txs
        self.budget_limits = loaded_limits

# ---------- FinTrack Menu ----------

def main() -> None:
    tracker = BudgetTracker()

    while True:
        print("\n===== FinTrack Menu =====")
        print("1. Load transactions from file")
        print("2. View all transactions")
        print("3. Add a new transaction")
        print("4. Category summary")
        print("5. Monthly spending matrix")
        print("6. Set a budget limit")
        print("7. Find refund/purchase matches")
        print("8. Search for a transaction by date")
        print("9. Export report to file")
        print("10. Save session")
        print("11. Load session")
        print("12. Quit")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            filename = input("Enter transaction filename (press Enter for transactions.txt): ").strip()
            if filename == "":
                filename = "transactions.txt"
            try:
                count = tracker.load_from_file(filename)
                print(f"Loaded {count} transactions from {filename}.")
            except FileNotFoundError:
                print(f"File '{filename}' not found.")
            except ValueError:
                print(f"Error reading numbers from '{filename}'.")

        elif choice == "2":
            tracker.view_all_transactions()

        elif choice == "3":
            date = get_valid_date("Enter date (MM/DD/YYYY): ")
            description = input("Enter description: ").strip()
            while description == "":
                description = input("Description cannot be blank. Enter description: ").strip()

            category = input("Enter category: ").strip()
            while category == "":
                category = input("Category cannot be blank. Enter category: ").strip()

            amount = get_valid_amount("Enter amount (negative = expense, positive = income/refund): ")
            tracker.add_transaction(date, description, category, amount)
            print("Transaction added.")

        elif choice == "4":
            tracker.print_category_summary()

        elif choice == "5":
            tracker.print_monthly_matrix()

        elif choice == "6":
            category = input("Enter category name: ").strip()
            while category == "":
                category = input("Category cannot be blank. Enter category name: ").strip()

            limit = get_valid_amount(f"Enter monthly budget limit for {category}: $")
            while limit < 0:
                print("Limit cannot be negative.")
                limit = get_valid_amount(f"Enter monthly budget limit for {category}: $")

            tracker.set_budget_limit(category, limit)
            print(f"Budget limit for {category} set to ${limit:.2f}.")

        elif choice == "7":
            matches = tracker.find_refund_matches()
            if len(matches) == 0:
                print("No matching purchase/refund pairs found.")
            else:
                print(f"\nFound {len(matches)} purchase/refund pair(s):")
                print("--------------------------------------------------------------------")
                for expense_tx, refund_tx in matches:
                    print(f"Purchase: {expense_tx}")
                    print(f"Refund  : {refund_tx}")
                    print("--------------------------------------------------------------------")

        elif choice == "8":
            target_date = get_valid_date("Enter date to search (MM/DD/YYYY): ")
            results = tracker.find_transactions_by_date(target_date)
            if len(results) == 0:
                print(f"No transactions found on {target_date}.")
            else:
                print(f"\nFound {len(results)} transaction(s) on {target_date}:")
                print("--------------------------------------------------------------------")
                for tx in results:
                    print(tx)
                print("--------------------------------------------------------------------")

        elif choice == "9":
            filename = input("Enter report filename (press Enter for report.txt): ").strip()
            if filename == "":
                filename = "report.txt"
            tracker.export_report(filename)
            print(f"Report exported to {filename}.")

        elif choice == "10":
            filename = input("Enter save filename (press Enter for session_save.txt): ").strip()
            if filename == "":
                filename = "session_save.txt"
            tracker.save_session(filename)
            print(f"Session saved to {filename}.")

        elif choice == "11":
            filename = input("Enter save filename to load (press Enter for session_save.txt): ").strip()
            if filename == "":
                filename = "session_save.txt"
            try:
                tracker.load_session(filename)
                print(f"Session loaded from {filename} ({len(tracker.transactions)} transactions, {len(tracker.budget_limits)} limits).")
            except FileNotFoundError:
                print(f"Save file '{filename}' not found.")

        elif choice == "12":
            print("Goodbye!")
            break

        else:
            print("Invalid option. Please choose 1-12.")

if __name__ == "__main__":
    main()







1