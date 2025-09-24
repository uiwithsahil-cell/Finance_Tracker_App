import tkinter as tk
from tkinter import messagebox, ttk
import requests
import json
import os
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class FinanceTracker:
    def __init__(self):
        self.transactions = []
        self.categories = ["Food", "Transport", "Entertainment", "Bills", "Salary", "Other"]
        self.types = ["Income", "Expense"]
        self.data_file = "transactions.json"
        self.api_key = "69039b2ef08c5941e17651e7"
        self.base_url = "https://v6.exchangerate-api.com/v6/"
        self.load_transactions()

    def load_transactions(self):
        """Load transactions from JSON file."""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r') as file:
                    self.transactions = json.load(file)
                    # Fix old transactions without type
                    for t in self.transactions:
                        if "type" not in t:
                            t["type"] = "Expense"
                            if t["usd_amount"] > 0:
                                t["usd_amount"] = -t["usd_amount"]
                self.save_transactions()
        except Exception as e:
            print(f"Error loading transactions: {e}")

    def save_transactions(self):
        """Save transactions to JSON file."""
        try:
            with open(self.data_file, 'w') as file:
                json.dump(self.transactions, file, indent=4)
        except Exception as e:
            print(f"Error saving transactions: {e}")

    def add_transaction(self, amount, category, currency, description, trans_type):
        """Add a new transaction with currency conversion to USD."""
        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError("Amount must be positive.")
            if category not in self.categories:
                raise ValueError("Invalid category.")
            if trans_type not in self.types:
                raise ValueError("Invalid transaction type.")

            # Convert to USD
            usd_amount = amount
            if currency != "USD":
                usd_amount = self.convert_currency(amount, currency, "USD")

            # Adjust for income/expense
            final_usd_amount = usd_amount if trans_type == "Income" else -usd_amount

            transaction = {
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "amount": amount,
                "usd_amount": final_usd_amount,
                "category": category,
                "currency": currency,
                "description": description,
                "type": trans_type
            }
            self.transactions.append(transaction)
            self.save_transactions()
            return True
        except ValueError as ve:
            messagebox.showerror("Error", str(ve))
            return False
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add transaction: {e}")
            return False

    def delete_transaction(self, index):
        """Delete a transaction by index."""
        try:
            if 0 <= index < len(self.transactions):
                self.transactions.pop(index)
                self.save_transactions()
                return True
            else:
                raise ValueError("Invalid transaction index.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete transaction: {e}")
            return False

    def convert_currency(self, amount, from_currency, to_currency):
        """Convert amount between currencies using API."""
        try:
            url = f"{self.base_url}{self.api_key}/latest/{from_currency}"
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            if data["result"] == "success":
                rate = data["conversion_rates"][to_currency]
                return amount * rate
            else:
                raise Exception("API request failed.")
        except requests.RequestException as e:
            raise Exception(f"API error: {e}")
        except KeyError:
            raise Exception("Invalid currency code.")

    def get_spending_by_category(self):
        """Calculate total spending by category in USD."""
        spending = {cat: {"Income": 0, "Expense": 0} for cat in self.categories}
        for transaction in self.transactions:
            amount = abs(transaction["usd_amount"])
            trans_type = transaction["type"]
            spending[transaction["category"]][trans_type] += amount
        return spending

    def get_balance(self):
        """Calculate total balance in USD."""
        return sum(t["usd_amount"] for t in self.transactions)

    def plot_spending_trend(self, canvas, trans_type):
        """Plot a pie chart of spending or income by category."""
        spending = self.get_spending_by_category()
        labels = [cat for cat, amounts in spending.items() if amounts[trans_type] > 0]
        sizes = [amounts[trans_type] for cat, amounts in spending.items() if amounts[trans_type] > 0]
        
        if not sizes:
            return None

        fig, ax = plt.subplots()
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
        ax.axis('equal')
        return FigureCanvasTkAgg(fig, master=canvas)

class FinanceTrackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Finance Tracker")
        self.tracker = FinanceTracker()
        self.setup_gui()
        self.update_balance()

    def setup_gui(self):
        """Set up the GUI components."""
        # Input frame
        input_frame = ttk.Frame(self.root, padding="10")
        input_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Amount
        ttk.Label(input_frame, text="Amount:").grid(row=0, column=0, padx=5, pady=5)
        self.amount_entry = ttk.Entry(input_frame)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)

        # Currency
        ttk.Label(input_frame, text="Currency:").grid(row=0, column=2, padx=5, pady=5)
        self.currency_entry = ttk.Entry(input_frame)
        self.currency_entry.insert(0, "USD")
        self.currency_entry.grid(row=0, column=3, padx=5, pady=5)

        # Category
        ttk.Label(input_frame, text="Category:").grid(row=1, column=0, padx=5, pady=5)
        self.category_combo = ttk.Combobox(input_frame, values=self.tracker.categories)
        self.category_combo.grid(row=1, column=1, padx=5, pady=5)
        self.category_combo.set(self.tracker.categories[0])

        # Transaction Type
        ttk.Label(input_frame, text="Type:").grid(row=1, column=2, padx=5, pady=5)
        self.type_combo = ttk.Combobox(input_frame, values=self.tracker.types)
        self.type_combo.grid(row=1, column=3, padx=5, pady=5)
        self.type_combo.set(self.tracker.types[0])

        # Description
        ttk.Label(input_frame, text="Description:").grid(row=2, column=0, padx=5, pady=5)
        self.desc_entry = ttk.Entry(input_frame)
        self.desc_entry.grid(row=2, column=1, columnspan=3, padx=5, pady=5, sticky=(tk.W, tk.E))

        # Buttons
        ttk.Button(input_frame, text="Add Transaction", command=self.add_transaction).grid(row=3, column=0, columnspan=2, pady=10)
        ttk.Button(input_frame, text="Delete Selected", command=self.delete_transaction).grid(row=3, column=2, columnspan=2, pady=10)

        # Transaction List
        self.transaction_listbox = tk.Listbox(self.root, height=10, width=60)
        self.transaction_listbox.grid(row=1, column=0, padx=10, pady=10)
        self.update_transaction_list()

        # Summary Frame
        summary_frame = ttk.Frame(self.root, padding="10")
        summary_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.balance_label = ttk.Label(summary_frame, text="Balance: $0.00")
        self.balance_label.grid(row=0, column=0, padx=5, pady=5)
        ttk.Button(summary_frame, text="Show Income Trends", command=lambda: self.show_spending_trend("Income")).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(summary_frame, text="Show Expense Trends", command=lambda: self.show_spending_trend("Expense")).grid(row=0, column=2, padx=5, pady=5)

        # Plot Frame
        self.plot_frame = ttk.Frame(self.root)
        self.plot_frame.grid(row=3, column=0, padx=10, pady=10)
        self.canvas = tk.Frame(self.plot_frame)
        self.canvas.grid(row=0, column=0)

    def add_transaction(self):
        """Handle adding a new transaction from GUI inputs."""
        amount = self.amount_entry.get()
        currency = self.currency_entry.get().upper()
        category = self.category_combo.get()
        trans_type = self.type_combo.get()
        description = self.desc_entry.get()

        if self.tracker.add_transaction(amount, category, currency, description, trans_type):
            self.update_transaction_list()
            self.update_balance()
            self.amount_entry.delete(0, tk.END)
            self.desc_entry.delete(0, tk.END)
            messagebox.showinfo("Success", "Transaction added successfully!")

    def delete_transaction(self):
        """Handle deleting a selected transaction."""
        try:
            selected = self.transaction_listbox.curselection()
            if not selected:
                messagebox.showerror("Error", "No transaction selected.")
                return
            index = selected[0]
            if self.tracker.delete_transaction(index):
                self.update_transaction_list()
                self.update_balance()
                messagebox.showinfo("Success", "Transaction deleted successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete transaction: {e}")

    def update_transaction_list(self):
        """Update the transaction listbox with current transactions."""
        self.transaction_listbox.delete(0, tk.END)
        for t in self.tracker.transactions:
            amount_sign = "+" if t["type"] == "Income" else "-"
            display = f"{t['date']} | {amount_sign}{t['amount']:.2f} {t['currency']} | {t['category']} | {t['type']} | {t['description']}"
            self.transaction_listbox.insert(tk.END, display)

    def update_balance(self):
        """Update the balance display."""
        balance = self.tracker.get_balance()
        self.balance_label.config(text=f"Balance: ${balance:.2f}")

    def show_spending_trend(self, trans_type):
        """Display a pie chart of spending or income trends."""
        for widget in self.canvas.winfo_children():
            widget.destroy()
        canvas = self.tracker.plot_spending_trend(self.canvas, trans_type)
        if canvas:
            canvas.get_tk_widget().pack()

if __name__ == "__main__":
    root = tk.Tk()
    app = FinanceTrackerGUI(root)
    root.mainloop()