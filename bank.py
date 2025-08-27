import tkinter as tk
from tkinter import messagebox, filedialog
import json
import hashlib
from datetime import datetime
import os

DATA_FILE = "bank_data.json"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

class Bank:
    def __init__(self, name, account, password_hash, balance=0):
        self.name = name
        self.account = account
        self.password_hash = password_hash
        self.balance = balance
        self.transactions = []

    def deposit(self, amount):
        if amount <= 0:
            return False, "Enter a positive amount."
        self.balance += amount
        self.add_transaction("Deposit", amount)
        return True, f"Deposited {amount}. New balance: {self.balance}"

    def withdraw(self, amount):
        if amount <= 0:
            return False, "Enter a positive amount."
        if amount > self.balance:
            return False, "Insufficient balance."
        self.balance -= amount
        self.add_transaction("Withdraw", amount)
        return True, f"Withdrew {amount}. New balance: {self.balance}"

    def add_transaction(self, txn_type, amount):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.transactions.append({"type": txn_type, "amount": amount, "timestamp": timestamp})

    def show_info(self):
        return f"Name: {self.name}\nAccount: {self.account}\nBalance: {self.balance}"

    def get_transactions(self):
        return self.transactions

    def to_dict(self):
        return {
            "name": self.name,
            "account": self.account,
            "password_hash": self.password_hash,
            "balance": self.balance,
            "transactions": self.transactions,
        }

    @staticmethod
    def from_dict(data):
        bank = Bank(data["name"], data["account"], data["password_hash"], data["balance"])
        bank.transactions = data.get("transactions", [])
        return bank

class BankApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Santu International Bank (SIB) - Advanced")
        self.geometry("500x550")
        self.configure(bg="#f0f5f5")

        self.accounts = self.load_data()
        self.current_account = None

        self.create_login_screen()

    def load_data(self):
        if not os.path.exists(DATA_FILE):
            return {}
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
            return {acc: Bank.from_dict(d) for acc, d in data.items()}

    def save_data(self):
        data = {acc: bank.to_dict() for acc, bank in self.accounts.items()}
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=4)

    def clear_screen(self):
        for widget in self.winfo_children():
            widget.destroy()

    def create_login_screen(self):
        self.clear_screen()

        tk.Label(self, text="🏦 Login to Santu International Bank", font=("Arial", 18, "bold"), bg="#004466", fg="white", pady=15).pack(fill="x")

        frame = tk.Frame(self, bg="#f0f5f5")
        frame.pack(pady=20)

        tk.Label(frame, text="Account Number:", font=("Arial", 12), bg="#f0f5f5").grid(row=0, column=0, sticky="e", pady=10)
        self.login_account = tk.Entry(frame, font=("Arial", 12))
        self.login_account.grid(row=0, column=1, pady=10)

        tk.Label(frame, text="Password:", font=("Arial", 12), bg="#f0f5f5").grid(row=1, column=0, sticky="e", pady=10)
        self.login_password = tk.Entry(frame, font=("Arial", 12), show="*")
        self.login_password.grid(row=1, column=1, pady=10)

        self.login_error = tk.Label(frame, bg="#f0f5f5", fg="red", font=("Arial", 10))
        self.login_error.grid(row=2, columnspan=2)

        btn_frame = tk.Frame(self, bg="#f0f5f5")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Login", command=self.try_login, bg="#004466", fg="white", width=15, font=("Arial", 12, "bold")).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame, text="Register", command=self.create_register_screen, bg="#008080", fg="white", width=15, font=("Arial", 12, "bold")).grid(row=0, column=1, padx=10)

    def try_login(self):
        acc = self.login_account.get().strip()
        pwd = self.login_password.get()
        if not acc or not pwd:
            self.login_error.config(text="Please enter account and password.")
            return
        if acc in self.accounts and self.accounts[acc].password_hash == hash_password(pwd):
            self.current_account = self.accounts[acc]
            self.create_main_screen()
        else:
            self.login_error.config(text="Invalid account or password.")

    def create_register_screen(self):
        self.clear_screen()

        tk.Label(self, text="📝 Register New Account", font=("Arial", 18, "bold"), bg="#004466", fg="white", pady=15).pack(fill="x")

        frame = tk.Frame(self, bg="#f0f5f5")
        frame.pack(pady=20)

        labels = ["Name:", "Account Number:", "Password:", "Confirm Password:", "Initial Deposit:"]
        self.reg_entries = []

        for i, text in enumerate(labels):
            tk.Label(frame, text=text, font=("Arial", 12), bg="#f0f5f5").grid(row=i, column=0, sticky="e", pady=8)
            ent = tk.Entry(frame, font=("Arial", 12))
            if "Password" in text:
                ent.config(show="*")
            ent.grid(row=i, column=1, pady=8)
            self.reg_entries.append(ent)

        self.reg_error = tk.Label(frame, bg="#f0f5f5", fg="red", font=("Arial", 10))
        self.reg_error.grid(row=len(labels), columnspan=2)

        btn_frame = tk.Frame(self, bg="#f0f5f5")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Register", command=self.try_register, bg="#008080", fg="white", width=15, font=("Arial", 12, "bold")).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame, text="Back to Login", command=self.create_login_screen, bg="#004466", fg="white", width=15, font=("Arial", 12, "bold")).grid(row=0, column=1, padx=10)

    def try_register(self):
        name = self.reg_entries[0].get().strip()
        acc_num = self.reg_entries[1].get().strip()
        pwd = self.reg_entries[2].get()
        pwd_confirm = self.reg_entries[3].get()
        initial_deposit = self.reg_entries[4].get().strip()

        if not all([name, acc_num, pwd, pwd_confirm, initial_deposit]):
            self.reg_error.config(text="All fields are required.")
            return
        if acc_num in self.accounts:
            self.reg_error.config(text="Account number already exists.")
            return
        if pwd != pwd_confirm:
            self.reg_error.config(text="Passwords do not match.")
            return
        try:
            deposit = float(initial_deposit)
            if deposit < 0:
                self.reg_error.config(text="Deposit must be zero or positive.")
                return
        except ValueError:
            self.reg_error.config(text="Initial deposit must be a number.")
            return

        password_hash = hash_password(pwd)
        new_account = Bank(name, acc_num, password_hash, deposit)
        if deposit > 0:
            new_account.add_transaction("Initial Deposit", deposit)

        self.accounts[acc_num] = new_account
        self.save_data()
        messagebox.showinfo("Success", "Account created! Please login.")
        self.create_login_screen()

    def create_main_screen(self):
        self.clear_screen()

        tk.Label(self, text=f"🏦 Welcome {self.current_account.name}", font=("Arial", 18, "bold"), bg="#004466", fg="white", pady=15).pack(fill="x")

        self.info_label = tk.Label(self, text=self.current_account.show_info(), font=("Arial", 14), bg="#f0f5f5", justify="left")
        self.info_label.pack(pady=10)

        tk.Label(self, text="Enter Amount:", font=("Arial", 12), bg="#f0f5f5").pack()
        self.amount_entry = tk.Entry(self, font=("Arial", 14))
        self.amount_entry.pack(pady=5)

        self.operation_error = tk.Label(self, fg="red", bg="#f0f5f5", font=("Arial", 10))
        self.operation_error.pack()

        btn_frame = tk.Frame(self, bg="#f0f5f5")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Deposit", command=self.deposit_money, bg="#00b33c", fg="white", width=12, font=("Arial", 12, "bold")).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame, text="Withdraw", command=self.withdraw_money, bg="#cc0000", fg="white", width=12, font=("Arial", 12, "bold")).grid(row=0, column=1, padx=10)

        tk.Button(self, text="Show Transaction History", command=self.show_transactions, bg="#004466", fg="white", width=22, font=("Arial", 12, "bold")).pack(pady=10)

        action_frame = tk.Frame(self, bg="#f0f5f5")
        action_frame.pack(pady=10)

        tk.Button(action_frame, text="Export Transactions", command=self.export_transactions, bg="#3366cc", fg="white", width=18, font=("Arial", 12, "bold")).grid(row=0, column=0, padx=10)
        tk.Button(action_frame, text="Logout", command=self.logout, bg="#888888", fg="white", width=12, font=("Arial", 12, "bold")).grid(row=0, column=1, padx=10)

    def deposit_money(self):
        self.operation_error.config(text="")
        try:
            amount = float(self.amount_entry.get())
        except ValueError:
            self.operation_error.config(text="Enter a valid number.")
            return
        success, msg = self.current_account.deposit(amount)
        if success:
            self.save_data()
            messagebox.showinfo("Success", msg)
            self.update_info()
        else:
            self.operation_error.config(text=msg)

    def withdraw_money(self):
        self.operation_error.config(text="")
        try:
            amount = float(self.amount_entry.get())
        except ValueError:
            self.operation_error.config(text="Enter a valid number.")
            return
        success, msg = self.current_account.withdraw(amount)
        if success:
            self.save_data()
            messagebox.showinfo("Success", msg)
            self.update_info()
        else:
            self.operation_error.config(text=msg)

    def update_info(self):
        self.info_label.config(text=self.current_account.show_info())

    def show_transactions(self):
        transactions = self.current_account.get_transactions()
        if not transactions:
            messagebox.showinfo("Transactions", "No transaction history available.")
            return
        win = tk.Toplevel(self)
        win.title("Transaction History")
        win.geometry("400x400")
        win.configure(bg="#f0f5f5")

        tk.Label(win, text="Transaction History", font=("Arial", 16, "bold"), bg="#004466", fg="white").pack(fill="x")

        text_area = tk.Text(win, font=("Courier", 12), bg="white")
        text_area.pack(expand=True, fill="both", padx=10, pady=10)

        lines = [f"{txn['timestamp']} | {txn['type']}: {txn['amount']}" for txn in transactions]
        text_area.insert("1.0", "\n".join(lines))
        text_area.config(state="disabled")

    def export_transactions(self):
        transactions = self.current_account.get_transactions()
        if not transactions:
            messagebox.showinfo("Export", "No transactions to export.")
            return

        filepath = filedialog.asksaveasfilename(defaultextension=".csv",
                                                filetypes=[("CSV files", "*.csv")],
                                                title="Save transaction history")
        if not filepath:
            return
        try:
            with open(filepath, "w", newline="") as file:
                file.write("Timestamp,Type,Amount\n")
                for txn in transactions:
                    file.write(f"{txn['timestamp']},{txn['type']},{txn['amount']}\n")
            messagebox.showinfo("Export", f"Transactions exported to:\n{filepath}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export: {e}")

    def logout(self):
        self.current_account = None
        self.create_login_screen()

if __name__ == "__main__":
    app = BankApp()
    app.mainloop()
