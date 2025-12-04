import json
from pathlib import Path
from datetime import datetime
from colorama import init, Fore, Style
import csv
import os
# Optional: use matplotlib if installed
try:
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
     HAS_MATPLOTLIB = False
init(autoreset=True)

DATA_FILE = Path("expenses.json")
CSV_EXPORT = Path("expenses_report.csv")

class Expense:
    def __init__(self, amount, category , note="", date=None):
        self.amount = amount
        self.category = category
        self.note = note
        self.date = date or datetime.now().strftime("%Y-%m-%d") 
    def to_dict(self):
        return{"amount": self.amount, "category":self.category, "note": self.note, "date": self.date}
class ExpenseTracker:
    def __init__(self):
        self.expenses = self.load_expenses()
    # ------------------ STORAGE -------------------#
    def load_expenses(self):
        if DATA_FILE.exists():
            try:
                with open (DATA_FILE, "r") as f:
                    return [Expense(**e) for e in json.load(f)]
            except:
                return[]
        return[]
    def save_expenses(self):
        with open(DATA_FILE, "w") as f:
            json.dump([e.to_dict() for e in self.expenses], f, indent=4)
    # ----------------- CRUD --------------------#
    def add_expense(self):
        try:
            amount = float(input(Fore.CYAN +"Enter amount: "))
        except ValueError:
            print(Fore.RED + "Invalid number.")
            return
        category = input(Fore.CYAN + "Category(Food, Bills, Transport ...): ").title()
        note = input(Fore.CYAN + "Note (optional): ")
        expense = Expense(amount, category, note)
        self.expenses.append(expense)
        self.save_expenses()
        print(Fore.GREEN + f"✔ Added: {amount} → {category}")
    def view_expenses(self, filter_month=None):
        if not self.expenses:
            print(Fore.YELLOW + "No expenses recorded.\n")
            return
        filtered = self.expenses
        if filter_month:
            filtered = [e for e in self.expenses if e.date.startswith(filter_month)]
        print(Fore.MAGENTA + "\n================Expenses===============")
        for idx, e in enumerate (filtered, 1):
            print(Fore.CYAN + f"{idx}. {e.date} | {e.category} | ${e.amount:.2f} | {e.note}")
        print(Fore.MAGENTA + "======================================\n")
    def delete_expense(self):
        self.view_expenses()
        if not self.expenses: return
        try:
            idx = int(input(Fore.CYAN + "Expense to delete: "))
            removed = self.expenses.pop(idx-1)
            self.save_expenses()
            print(Fore.RED + f"✅ Deleted: {removed.amount} → {removed.category}")
        except (ValueError, IndexError):
            print(Fore.RED + "Invalid selection.")
    def edit_expense(self):
        self.view_expenses()
        if not self.expenses: return
        try:
            idx = int(input(Fore.CYAN + "Expense number to edit:"))
            exp = self.expenses[idx-1]
            exp.amount = float(input(Fore.CYAN + f"Amount ({exp.amount}): ") or exp.amount)
            exp.category = input(Fore.CYAN + f"Category ({exp.category}): ").title() or exp.category
            exp.note = input(Fore.CYAN + f"Note ({exp.note}): ") or exp.note
            self.save_expenses()
            print(Fore.GREEN + "✅ Expense updated.")
        except (ValueError, IndexError):
            print(Fore.RED + "Invalid selection.")
    #------------------ SUMMARY / ANALYTICS --------------------#
    def show_summary(self):
        if not self.expenses:
            print(Fore.YELLOW + "No expenses to summarize.\n")
            return
        total = sum(e.amount for e in self.expenses)
        print(Fore.GREEN + f"\n💰 Total Expenses: ${total:.2f}")
        summary = {}
        for e in self.expenses:
            summary[e.category] = summary.get(e.category, 0) + e.amount
            print(Fore.BLUE + "📊 Expenses by Category")
            for cat, amt in summary.items():
                print(Fore.CYAN + f"- {cat}: ${amt:.2f}")
        # ASCII Chart
        print(Fore.MAGENTA + "\n📈 Expense Bar Chart:")
        max_len = max(len(cat) for cat in summary)
        max_amt = max(summary.values())
        for cat, amt in summary.items():
            bar = "🟩" * int((amt / max_amt) * 30)
            print(f"{cat.ljust(max_len)} |  + {bar}  ${amt:.2f}")
        # Optional Matplotlib Chart
        if HAS_MATPLOTLIB:
            plt.bar(summary.keys(), summary.values(), color='skyblue')
            plt.title('Expenses by Category')
            plt.ylabel('Amount ($)')
            plt.show()
    #------------------ EXPORT --------------------#
    def export_csv(self):
        if not self.expenses:
            print(Fore.YELLOW + "No expenses to export.\n")
            return
        with open(CSV_EXPORT, "w", newline='') as f:
            fieldnames = ["date", "category", "amount", "note"]
            writer = csv.DictWriter( f, fieldnames=["date", "category", "amount", "note"])
            writer.writeheader()
            for e in self.expenses:
                writer.writerow(e.to_dict())
        print(Fore.GREEN + f"✅ Expenses exported to {CSV_EXPORT.resolve()}\n")
# --------------------------- MAIN MENU --------------------------------#
def main():
    tracker = ExpenseTracker()
    while True:
        print(Fore.MAGENTA + "\n==================ELITE EXPENSE TRACKER=========================")
        print(Fore.CYAN + "1. Add Expense") 
        print(Fore.CYAN + "2. View Expenses")
        print(Fore.CYAN + "3. Edit Expense")
        print(Fore.CYAN + "4. Delete Expense")
        print(Fore.CYAN + "5. Show Summary / Charts")
        print(Fore.CYAN + "6. Export CSV")
        print(Fore.CYAN + "7. Exit")
        print(Fore.MAGENTA +"======================================================")
        choice = input(Fore.YELLOW + "Enter choice: ").strip()
        if choice == "1": tracker.add_expense()
        elif choice == "2": tracker.view_expenses()
        elif choice == "3": tracker.edit_expense()
        elif choice == "4": tracker.delete_expense()
        elif choice == "5": tracker.show_summary()
        elif choice == "6": tracker.export_csv()
        elif choice == "7":
            print(Fore.CYAN + "Goodbye 👋")
            break
        else:
            print(Fore.RED + "Invalid choice. Try again.")
if __name__=="__main__":
    main()
    
