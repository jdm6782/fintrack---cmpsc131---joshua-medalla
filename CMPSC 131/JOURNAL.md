# FinTrack — Developer Journal

**COURSE:** CMPSC 131 -- Fall 2026  
**INSTRUCTOR:** Rifat Sabbir Mansur  
**STUDENT:** Joshua Medalla  


### MILESTONES - M1 ###
## Entry 1 — November 28, 2026 
* **Challenge / Bug:** When I first wrote the code to load transactions.txt, the file loaded fine, but trying to add up the amounts later kept giving me an error because the numbers were still saved as strings instead of floats.

* **What I Tried & Learned:** I printed out the type of tx.amount to see what was going on and realized that .split(",") turns every single part of the line into a string, even the number at the end.

* **Solution:** I put float() around parts[3].strip() in load_from_file before making each transaction object so adding and subtracting amounts worked.

## Entry 2 — December 1, 2026
* **Challenge / Bug:** When I first built the menu loop skeleton in main(), picking an option like "view all transactions" would run once and then exit the program instead of going back to the menu.

* **What I Tried & Learned:** I checked my while loop condition and realized I didn't have the menu print and input() inside the loop body, so python finished the first choice and hit the end of main(). Putting the menu inside a while True loop and only using break when the user picks 12 (Quit) fixed the issue. 

* **Solution:** Moving the menu prompt inside the while True loop keeps the program running until the user chooses Quit.


- - - - - - - 

### MILESTONES - M2 ###
## Entry 3 — December 4, 2026
* **Challenge / Bug:** When I worked on option 4 (Category Summary) and option 6 (Set a budget limit), almost every category was getting flagged as over budget even when my spending was way below the limit.

* **What I Tried & Learned:** I set a breakpoint inside the category summary loop and looked through the variables in the VS Code debugger. I saw two things: expenses were stored as negative numbers (like -158.57) while limits were positive, and I was comparing a 4-month total against a 1-month limit. While testing limits, I also noticed typing lowercase "groceries" vs capitalized "Groceries" got treated as separate categories because it is case sensitive.

* **Solution:** I flipped the negative totals to positive and divided by the number of active months so it compares average monthly spending against the monthly limit, which made Groceries properly flag *** OVER BUDGET *** (116%) at $150.00.

## Entry 4 — December 7, 2026
* **Challenge / Bug:** While making the 12-month spending matrix and the recursive date search, I had two main issues. First, I kept mixing up which column each month went into in the 2D list. Second, sorting dates as regular strings was putting "01/15/2027" before "12/01/2026" instead of real calendar order.

* **What I Tried & Learned:** For the 2D matrix, I made a grid of 0.0 values and subtracted 1 from the month number so months 1 through 12 matched indexes 0 through 11. For the date search, I wrote a quick function to split the date into (year, month, day) numbers so it sorts by year first, and added a loop to check left and right in case there were multiple transactions on the same day.

* **Solution:** Both the 12-month matrix and recursive binary search now line up properly, and searching 03/16/2026 returns both transactions from that date.


- - - - - - - 

### MILESTONES - M3 ###
## Entry 5 — December 10, 2026
* **Challenge / Bug:** When I was working on option 7 (Find refund/purchase matches), the assignment said we weren't allowed to use nested loops, so I had to use two pointers instead. At first, sorting my transaction list directly messed up the original order shown in option 2 (View all transactions).

* **What I Tried & Learned:** I switched to sorted() on a copy of the list instead so the main list remained unchanged. Then I put one pointer at the start (lowest negative expense) and one at the end (highest positive refund) and moved them inward, checking if their sum was within 0.01 of zero in case of decimal rounding.

* **Solution:** The two-pointer loop finds both exact purchase and refund pairs (-$120.00 / +$120.00 and -$64.99 / +$64.99) in one pass without messing up the order of my main transaction list.

## Entry 6 — December 12, 2026
* **Challenge / Bug:** For options 10 and 11 (Save / Load session), I needed a simple text file format that could store both my budget limits dictionary and my transactions in one file without mixing them up when reading them back in.

* **What I Tried & Learned:** I put LIMIT| at the start of budget limit lines and TX| at the start of transaction lines so load_session can tell them apart easily when splitting by "|". After I was done with that, I tested all 12 menu options from start to finish in VS Code loading the 37 transactions, adding a new one, setting Groceries to $150.00, exporting report.txt, and reloading session_save.txt.

* **Solution:** Both report export and session save/load worked as intended, and all 12 menu options passed the testing.
