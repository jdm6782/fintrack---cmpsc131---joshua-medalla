# FinTrack — Personal Budget & Expense Tracker

**COURSE:** CMPSC 131 -- Fall 2026  
**INSTRUCTOR:** Rifat Sabbir Mansur  
**STUDENT:** Joshua Medalla  


## Project Overview
FinTrack is a command-line personal budget and expense tracker made in Python using only the topics we learned in CMPSC 131. It loads transactions from a text file (transactions.txt), lets you add new transactions, tracks spending by category with monthly budget limits, builds a 12-month spending matrix, matches purchases with refunds, searches transactions by date, and saves/loads sessions and reports.


## Files in Repository

* fintrack.py — The main Python program with the Transaction and BudgetTracker classes, helper functions, and menu loop.

* transactions.txt — The starting transaction dataset used to test the program.

* README.md — Project overview, how to run it, the command list, data file format, and known limitations.

* JOURNAL.md — Dated developer journal tracking bugs, testing, and fixes across Milestones 1–3.

* Screenshots — Demo screenshots showing each required feature working.

* DEMO.md — Captioned demo screenshots showing all core features working.


## How to Set Up & Run
1. Download the project folder and open it in VS Code.
2. Make sure fintrack.py and transactions.txt are in the same folder.
3. Run python fintrack.py in the terminal.
4. Pick a number (1–12) from the menu to use each feature.


## Data File Format (transactions.txt)
Each line in transactions.txt is one transaction separated by commas:
```text
MM/DD/YYYY,description,category,amount
```
* **Date:** MM/DD/YYYY format (example: 02/18/2026)
* **Description:** What the transaction was for (no commas)
* **Category:** Category name like Groceries, Rent, Dining, or Income
* **Amount:** Dollar amount (negative for expenses like -45.00, positive for income or refunds like 100.00)


## Full Command List
1. **Load transactions from file** — Parses transactions.txt (or a user-specified filename) into Transaction objects using string methods without the csv module, appended to the tracker's list.

2. **View all transactions** — Prints all loaded transactions in a readable, aligned format.

3. **Add a new transaction** — Prompts the user for date, description, category, and amount, validating the input with a while loop that re-prompts on bad input before accepting it.

4. **Category summary** — Uses a dictionary to print total spent per category and flags any category that exceeds its set limit with *** OVER BUDGET ***.

5. **Monthly spending matrix** — Builds and prints a 2D list as an aligned table where rows are categories seen in the data, columns are months 1–12, and cells are total spent in that category that month.

6. **Set a budget limit** — Sets or updates the monthly limit for a category in the budget_limits dictionary.

7. **Find refund/purchase matches** — Sorts a copy of transactions by amount and uses the two-pointer technique to find pairs whose amounts sum to approximately zero, reporting them as likely purchase/refund pairs.

8. **Search for a transaction by date** — Sorts a copy of transactions by date and uses a recursive binary search to find and display all transactions on a given date.

9. **Export report to file** — Writes a formatted .txt report containing the category summary and monthly matrix to a new file.

10. **Save session** — Writes all current transactions and budget limits to a plain-text save file.

11. **Load session** — Reads the save file back in, fully restoring transactions and budget limits.

12. **Quit** — Exits the program.


## Known Issues & Limitations
* **Case-Sensitive Categories:** Category names are case-sensitive in Python, so "Groceries" and "groceries" show up as separate categories if capitalized differently.

* **No Commas in Descriptions:** Because lines are split manually with .split(","), using a comma inside a description breaks the 4-column format.

* **Wide Table Wrapping:** The 12-month matrix is wide enough that Sep–Dec can wrap onto a second line in narrow terminal windows unless you widen the window.

* **Same-Month Grouping Across Years:** The 12-month matrix groups transactions by month number (1–12), so entries from the same month in different years combine into the same column.
