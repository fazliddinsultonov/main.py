# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import pickle
import os
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import calendar

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Premium Xarajatlar Kuzatuvi")
        self.root.geometry("1400x800")
        self.root.configure(bg="#0a0e27")
        
        # Ranglar
        self.colors = {
            'bg_dark': '#0a0e27',
            'bg_medium': '#16213e',
            'bg_light': '#1f4068',
            'accent': '#00d4ff',
            'success': '#00ff88',
            'warning': '#ffa500',
            'danger': '#ff4757',
            'text': '#ffffff'
        }
        
        # Ma'lumotlar
        self.data_file = "expenses_data.pkl"
        self.expenses = []
        self.budget = {}
        self.load_data()
        
        self.setup_ui()
        self.load_expenses()
        self.update_dashboard()
        
    def setup_ui(self):
        # Asosiy container
        main_container = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Sidebar
        sidebar = tk.Frame(main_container, bg=self.colors['bg_medium'], width=250)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)
        
        # Logo va sarlavha
        logo_frame = tk.Frame(sidebar, bg=self.colors['bg_medium'])
        logo_frame.pack(pady=30)
        
        tk.Label(logo_frame, text="EXPENSE", font=("Arial", 20, "bold"),
                bg=self.colors['bg_medium'], fg=self.colors['accent']).pack()
        tk.Label(logo_frame, text="TRACKER", font=("Arial", 20, "bold"),
                bg=self.colors['bg_medium'], fg=self.colors['success']).pack()
        
        # Menu tugmalari
        self.current_page = tk.StringVar(value="dashboard")
        
        menu_buttons = [
            ("Dashboard", "dashboard", "📊"),
            ("Xarajatlar", "expenses", "💰"),
            ("Statistika", "statistics", "📈"),
            ("Byudjet", "budget", "🎯"),
        ]
        
        for text, page, icon in menu_buttons:
            btn = tk.Button(sidebar, text=f"{icon}  {text}", 
                          font=("Arial", 12, "bold"),
                          bg=self.colors['bg_light'] if page == "dashboard" else self.colors['bg_medium'],
                          fg=self.colors['text'],
                          activebackground=self.colors['bg_light'],
                          cursor="hand2",
                          bd=0,
                          padx=20, pady=15,
                          anchor="w",
                          command=lambda p=page: self.switch_page(p))
            btn.pack(fill=tk.X, padx=10, pady=5)
        
        # Content area
        self.content_frame = tk.Frame(main_container, bg=self.colors['bg_dark'])
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Sahifalarni yaratish
        self.pages = {}
        self.create_dashboard_page()
        self.create_expenses_page()
        self.create_statistics_page()
        self.create_budget_page()
        
        self.switch_page("dashboard")
        
    def create_dashboard_page(self):
        page = tk.Frame(self.content_frame, bg=self.colors['bg_dark'])
        self.pages['dashboard'] = page
        
        # Sarlavha
        header = tk.Frame(page, bg=self.colors['bg_dark'])
        header.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(header, text="Dashboard", font=("Arial", 28, "bold"),
                bg=self.colors['bg_dark'], fg=self.colors['text']).pack(side=tk.LEFT)
        
        now = datetime.now()
        tk.Label(header, text=now.strftime("%d %B, %Y"), font=("Arial", 12),
                bg=self.colors['bg_dark'], fg=self.colors['accent']).pack(side=tk.RIGHT)
        
        # Statistika kartochkalari
        cards_frame = tk.Frame(page, bg=self.colors['bg_dark'])
        cards_frame.pack(fill=tk.X, pady=10)
        
        self.total_label = tk.Label(cards_frame, text="0", font=("Arial", 24, "bold"),
                                    bg=self.colors['bg_medium'], fg=self.colors['danger'])
        self.monthly_label = tk.Label(cards_frame, text="0", font=("Arial", 24, "bold"),
                                      bg=self.colors['bg_medium'], fg=self.colors['warning'])
        self.daily_label = tk.Label(cards_frame, text="0", font=("Arial", 24, "bold"),
                                    bg=self.colors['bg_medium'], fg=self.colors['success'])
        
        self.create_stat_card(cards_frame, "Jami Xarajat", self.total_label, 0)
        self.create_stat_card(cards_frame, "Bu Oy", self.monthly_label, 1)
        self.create_stat_card(cards_frame, "Bugun", self.daily_label, 2)
        
        # Grafik va oxirgi xarajatlar
        bottom_frame = tk.Frame(page, bg=self.colors['bg_dark'])
        bottom_frame.pack(fill=tk.BOTH, expand=True, pady=20)
        
        # Grafik
        chart_container = tk.Frame(bottom_frame, bg=self.colors['bg_medium'])
        chart_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(chart_container, text="Oxirgi 7 kun", font=("Arial", 14, "bold"),
                bg=self.colors['bg_medium'], fg=self.colors['text']).pack(pady=10)
        
        self.dashboard_chart_frame = tk.Frame(chart_container, bg=self.colors['bg_medium'])
        self.dashboard_chart_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Oxirgi xarajatlar
        recent_container = tk.Frame(bottom_frame, bg=self.colors['bg_medium'], width=400)
        recent_container.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(10, 0))
        recent_container.pack_propagate(False)
        
        tk.Label(recent_container, text="Oxirgi Xarajatlar", font=("Arial", 14, "bold"),
                bg=self.colors['bg_medium'], fg=self.colors['text']).pack(pady=10)
        
        self.recent_list = tk.Listbox(recent_container, bg=self.colors['bg_light'],
                                      fg=self.colors['text'], font=("Arial", 10),
                                      bd=0, highlightthickness=0)
        self.recent_list.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
    def create_stat_card(self, parent, title, value_label, col):
        card = tk.Frame(parent, bg=self.colors['bg_medium'], relief=tk.RAISED)
        card.grid(row=0, column=col, padx=10, sticky="ew", ipady=10)
        parent.columnconfigure(col, weight=1)
        
        title_label = tk.Label(card, text=title, font=("Arial", 12),
                bg=self.colors['bg_medium'], fg=self.colors['accent'])
        title_label.grid(row=0, column=0, pady=(20, 5), padx=20)
        
        value_label.configure(bg=self.colors['bg_medium'])
        value_label.grid(row=1, column=0, pady=(5, 20), padx=20)
        
    def create_expenses_page(self):
        page = tk.Frame(self.content_frame, bg=self.colors['bg_dark'])
        self.pages['expenses'] = page
        
        # Sarlavha
        tk.Label(page, text="Xarajatlarni Boshqarish", font=("Arial", 28, "bold"),
                bg=self.colors['bg_dark'], fg=self.colors['text']).pack(anchor=tk.W, pady=(0, 20))
        
        # Ikkiga bo'lingan layout
        content = tk.Frame(page, bg=self.colors['bg_dark'])
        content.pack(fill=tk.BOTH, expand=True)
        
        # Chap panel - Yangi xarajat
        left_panel = tk.Frame(content, bg=self.colors['bg_medium'], width=450)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        left_panel.pack_propagate(False)
        
        tk.Label(left_panel, text="Yangi Xarajat Qoshish", font=("Arial", 16, "bold"),
                bg=self.colors['bg_medium'], fg=self.colors['accent']).pack(pady=20)
        
        # Form
        form_frame = tk.Frame(left_panel, bg=self.colors['bg_medium'])
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20)
        
        # Summa
        tk.Label(form_frame, text="Summa (so'm):", font=("Arial", 11),
                bg=self.colors['bg_medium'], fg=self.colors['text']).pack(anchor=tk.W, pady=(10, 5))
        self.amount_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.amount_var, font=("Arial", 14),
                bg=self.colors['bg_light'], fg=self.colors['text'],
                insertbackground=self.colors['accent'], bd=0).pack(fill=tk.X, ipady=8)
        
        # Kategoriya
        tk.Label(form_frame, text="Kategoriya:", font=("Arial", 11),
                bg=self.colors['bg_medium'], fg=self.colors['text']).pack(anchor=tk.W, pady=(15, 5))
        
        categories = ["Oziq-ovqat", "Transport", "Kommunal", "Salomatlik", 
                     "Kiyim-kechak", "Oyin-kulgi", "Ta'lim", "Boshqa"]
        self.category_var = tk.StringVar(value=categories[0])
        
        cat_menu = ttk.Combobox(form_frame, textvariable=self.category_var,
                               values=categories, state="readonly", font=("Arial", 12))
        cat_menu.pack(fill=tk.X, ipady=5)
        
        # Tavsif
        tk.Label(form_frame, text="Tavsif:", font=("Arial", 11),
                bg=self.colors['bg_medium'], fg=self.colors['text']).pack(anchor=tk.W, pady=(15, 5))
        self.description_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.description_var, font=("Arial", 12),
                bg=self.colors['bg_light'], fg=self.colors['text'],
                insertbackground=self.colors['accent'], bd=0).pack(fill=tk.X, ipady=8)
        
        # Sana
        tk.Label(form_frame, text="Sana:", font=("Arial", 11),
                bg=self.colors['bg_medium'], fg=self.colors['text']).pack(anchor=tk.W, pady=(15, 5))
        
        date_frame = tk.Frame(form_frame, bg=self.colors['bg_medium'])
        date_frame.pack(fill=tk.X)
        
        now = datetime.now()
        self.day_var = tk.StringVar(value=str(now.day))
        self.month_var = tk.StringVar(value=str(now.month))
        self.year_var = tk.StringVar(value=str(now.year))
        
        tk.Entry(date_frame, textvariable=self.day_var, width=4, font=("Arial", 12),
                bg=self.colors['bg_light'], fg=self.colors['text'], justify=tk.CENTER).pack(side=tk.LEFT, padx=2)
        tk.Label(date_frame, text="/", bg=self.colors['bg_medium'], fg=self.colors['text']).pack(side=tk.LEFT)
        tk.Entry(date_frame, textvariable=self.month_var, width=4, font=("Arial", 12),
                bg=self.colors['bg_light'], fg=self.colors['text'], justify=tk.CENTER).pack(side=tk.LEFT, padx=2)
        tk.Label(date_frame, text="/", bg=self.colors['bg_medium'], fg=self.colors['text']).pack(side=tk.LEFT)
        tk.Entry(date_frame, textvariable=self.year_var, width=6, font=("Arial", 12),
                bg=self.colors['bg_light'], fg=self.colors['text'], justify=tk.CENTER).pack(side=tk.LEFT, padx=2)
        
        # Qoshish tugmasi
        tk.Button(form_frame, text="Xarajat Qoshish", font=("Arial", 13, "bold"),
                 bg=self.colors['accent'], fg=self.colors['bg_dark'],
                 activebackground=self.colors['success'], cursor="hand2",
                 command=self.add_expense, bd=0).pack(fill=tk.X, pady=30, ipady=10)
        
        # Ong panel - Xarajatlar royxati
        right_panel = tk.Frame(content, bg=self.colors['bg_medium'])
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        tk.Label(right_panel, text="Barcha Xarajatlar", font=("Arial", 16, "bold"),
                bg=self.colors['bg_medium'], fg=self.colors['accent']).pack(pady=20)
        
        # Treeview
        tree_frame = tk.Frame(right_panel, bg=self.colors['bg_medium'])
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        columns = ("Sana", "Kategoriya", "Tavsif", "Summa")
        self.expense_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=20)
        
        self.expense_tree.heading("Sana", text="Sana")
        self.expense_tree.heading("Kategoriya", text="Kategoriya")
        self.expense_tree.heading("Tavsif", text="Tavsif")
        self.expense_tree.heading("Summa", text="Summa")
        
        self.expense_tree.column("Sana", width=100)
        self.expense_tree.column("Kategoriya", width=120)
        self.expense_tree.column("Tavsif", width=200)
        self.expense_tree.column("Summa", width=100)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.expense_tree.yview)
        self.expense_tree.configure(yscrollcommand=scrollbar.set)
        
        self.expense_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Ochirish tugmasi
        tk.Button(right_panel, text="Tanlanganni Ochirish", font=("Arial", 11, "bold"),
                 bg=self.colors['danger'], fg=self.colors['text'],
                 command=self.delete_expense, cursor="hand2", bd=0).pack(pady=(0, 20), ipady=8, ipadx=20)
        
    def create_statistics_page(self):
        page = tk.Frame(self.content_frame, bg=self.colors['bg_dark'])
        self.pages['statistics'] = page
        
        tk.Label(page, text="Statistika va Tahlil", font=("Arial", 28, "bold"),
                bg=self.colors['bg_dark'], fg=self.colors['text']).pack(anchor=tk.W, pady=(0, 20))
        
        # Vaqt oraligini tanlash
        period_frame = tk.Frame(page, bg=self.colors['bg_medium'])
        period_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(period_frame, text="Davr:", font=("Arial", 12),
                bg=self.colors['bg_medium'], fg=self.colors['text']).pack(side=tk.LEFT, padx=20, pady=15)
        
        self.period_var = tk.StringVar(value="Bu oy")
        for period in ["Bu hafta", "Bu oy", "Bu yil", "Hammasi"]:
            tk.Radiobutton(period_frame, text=period, variable=self.period_var,
                          value=period, font=("Arial", 11),
                          bg=self.colors['bg_medium'], fg=self.colors['text'],
                          selectcolor=self.colors['bg_light'],
                          command=self.update_statistics).pack(side=tk.LEFT, padx=10)
        
        # Grafiklar
        charts_container = tk.Frame(page, bg=self.colors['bg_dark'])
        charts_container.pack(fill=tk.BOTH, expand=True)
        
        # Chap grafik - Kategoriyalar
        left_chart = tk.Frame(charts_container, bg=self.colors['bg_medium'])
        left_chart.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(left_chart, text="Kategoriyalar bo'yicha", font=("Arial", 14, "bold"),
                bg=self.colors['bg_medium'], fg=self.colors['accent']).pack(pady=10)
        
        self.category_chart_frame = tk.Frame(left_chart, bg=self.colors['bg_medium'])
        self.category_chart_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Ong grafik - Vaqt grafigi
        right_chart = tk.Frame(charts_container, bg=self.colors['bg_medium'])
        right_chart.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        tk.Label(right_chart, text="Vaqt bo'yicha", font=("Arial", 14, "bold"),
                bg=self.colors['bg_medium'], fg=self.colors['accent']).pack(pady=10)
        
        self.time_chart_frame = tk.Frame(right_chart, bg=self.colors['bg_medium'])
        self.time_chart_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
    def create_budget_page(self):
        page = tk.Frame(self.content_frame, bg=self.colors['bg_dark'])
        self.pages['budget'] = page
        
        tk.Label(page, text="Oylik Byudjet", font=("Arial", 28, "bold"),
                bg=self.colors['bg_dark'], fg=self.colors['text']).pack(anchor=tk.W, pady=(0, 20))
        
        # Byudjet sozlash
        budget_container = tk.Frame(page, bg=self.colors['bg_medium'])
        budget_container.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(budget_container, text="Kategoriyalar uchun oylik byudjet belgilang",
                font=("Arial", 14), bg=self.colors['bg_medium'],
                fg=self.colors['accent']).pack(pady=20)
        
        # Kategoriyalar grid
        grid_frame = tk.Frame(budget_container, bg=self.colors['bg_medium'])
        grid_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=20)
        
        categories = ["Oziq-ovqat", "Transport", "Kommunal", "Salomatlik",
                     "Kiyim-kechak", "Oyin-kulgi", "Ta'lim", "Boshqa"]
        
        self.budget_vars = {}
        
        for i, cat in enumerate(categories):
            row = i // 2
            col = i % 2
            
            cat_frame = tk.Frame(grid_frame, bg=self.colors['bg_light'])
            cat_frame.grid(row=row, column=col, padx=20, pady=15, sticky="ew")
            grid_frame.columnconfigure(col, weight=1)
            
            tk.Label(cat_frame, text=cat, font=("Arial", 12, "bold"),
                    bg=self.colors['bg_light'], fg=self.colors['text']).pack(anchor=tk.W, padx=15, pady=(10, 5))
            
            var = tk.StringVar(value=str(self.budget.get(cat, 0)))
            self.budget_vars[cat] = var
            
            entry = tk.Entry(cat_frame, textvariable=var, font=("Arial", 13),
                           bg=self.colors['bg_medium'], fg=self.colors['text'],
                           insertbackground=self.colors['accent'], bd=0)
            entry.pack(fill=tk.X, padx=15, pady=(5, 10), ipady=5)
        
        # Saqlash tugmasi
        tk.Button(budget_container, text="Byudjetni Saqlash", font=("Arial", 13, "bold"),
                 bg=self.colors['success'], fg=self.colors['bg_dark'],
                 command=self.save_budget, cursor="hand2", bd=0).pack(pady=30, ipady=10, ipadx=30)
        
    def switch_page(self, page_name):
        for page in self.pages.values():
            page.pack_forget()
        
        self.pages[page_name].pack(fill=tk.BOTH, expand=True)
        self.current_page.set(page_name)
        
        # Sidebar tugmalarini yangilash
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Frame):
                for child in widget.winfo_children():
                    if isinstance(child, tk.Frame):
                        for btn in child.winfo_children():
                            if isinstance(btn, tk.Button):
                                btn.configure(bg=self.colors['bg_medium'])
        
        if page_name == "dashboard":
            self.update_dashboard()
        elif page_name == "statistics":
            self.update_statistics()
            
    def add_expense(self):
        try:
            amount = float(self.amount_var.get())
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Xato", "Summani togri kiriting!")
            return
        
        category = self.category_var.get()
        description = self.description_var.get().strip()
        
        try:
            day = int(self.day_var.get())
            month = int(self.month_var.get())
            year = int(self.year_var.get())
            date = datetime(year, month, day)
        except ValueError:
            messagebox.showerror("Xato", "Sanani togri kiriting!")
            return
        
        expense = {
            'id': len(self.expenses) + 1,
            'amount': amount,
            'category': category,
            'description': description if description else category,
            'date': date
        }
        
        self.expenses.append(expense)
        self.save_data()
        self.load_expenses()
        self.update_dashboard()
        
        # Formani tozalash
        self.amount_var.set("")
        self.description_var.set("")
        
        messagebox.showinfo("Muvaffaqiyat", "Xarajat qoshildi!")
        
    def delete_expense(self):
        selection = self.expense_tree.selection()
        if not selection:
            messagebox.showwarning("Ogohlantirish", "Xarajatni tanlang!")
            return
        
        if messagebox.askyesno("Tasdiqlash", "Xarajatni ochirmoqchimisiz?"):
            item = self.expense_tree.item(selection[0])
            expense_id = int(item['tags'][0])
            
            self.expenses = [e for e in self.expenses if e['id'] != expense_id]
            self.save_data()
            self.load_expenses()
            self.update_dashboard()
            
    def load_expenses(self):
        for item in self.expense_tree.get_children():
            self.expense_tree.delete(item)
        
        for expense in sorted(self.expenses, key=lambda x: x['date'], reverse=True):
            date_str = expense['date'].strftime("%d/%m/%Y")
            self.expense_tree.insert("", tk.END, values=(
                date_str,
                expense['category'],
                expense['description'],
                f"{expense['amount']:,.0f} som"
            ), tags=(str(expense['id']),))
            
    def update_dashboard(self):
        now = datetime.now()
        
        # Jami
        total = sum(e['amount'] for e in self.expenses)
        self.total_label.config(text=f"{total:,.0f} som")
        
        # Bu oy
        monthly = sum(e['amount'] for e in self.expenses 
                     if e['date'].month == now.month and e['date'].year == now.year)
        self.monthly_label.config(text=f"{monthly:,.0f} som")
        
        # Bugun
        daily = sum(e['amount'] for e in self.expenses 
                   if e['date'].date() == now.date())
        self.daily_label.config(text=f"{daily:,.0f} som")
        
        # Oxirgi 7 kun grafigi
        self.plot_last_7_days()
        
        # Oxirgi xarajatlar
        self.recent_list.delete(0, tk.END)
        recent = sorted(self.expenses, key=lambda x: x['date'], reverse=True)[:10]
        for exp in recent:
            text = f"{exp['date'].strftime('%d/%m')} - {exp['category']}: {exp['amount']:,.0f}"
            self.recent_list.insert(tk.END, text)
            
    def plot_last_7_days(self):
        for widget in self.dashboard_chart_frame.winfo_children():
            widget.destroy()
        
        fig = Figure(figsize=(6, 3), facecolor=self.colors['bg_medium'])
        ax = fig.add_subplot(111)
        
        now = datetime.now()
        dates = [(now - timedelta(days=i)).date() for i in range(6, -1, -1)]
        amounts = []
        
        for date in dates:
            daily_total = sum(e['amount'] for e in self.expenses if e['date'].date() == date)
            amounts.append(daily_total)
        
        labels = [d.strftime('%d/%m') for d in dates]
        
        ax.plot(labels, amounts, color=self.colors['accent'], linewidth=2, marker='o')
        ax.fill_between(range(len(amounts)), amounts, alpha=0.3, color=self.colors['accent'])
        
        ax.set_facecolor(self.colors['bg_light'])
        ax.tick_params(colors=self.colors['text'])
        ax.spines['bottom'].set_color(self.colors['text'])
        ax.spines['top'].set_color(self.colors['text'])
        ax.spines['left'].set_color(self.colors['text'])
        ax.spines['right'].set_color(self.colors['text'])
        
        canvas = FigureCanvasTkAgg(fig, self.dashboard_chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
    def update_statistics(self):
        period = self.period_var.get()
        now = datetime.now()
        
        # Davr bo'yicha filtrlash
        if period == "Bu hafta":
            start_date = now - timedelta(days=now.weekday())
            filtered = [e for e in self.expenses if e['date'] >= start_date]
        elif period == "Bu oy":
            filtered = [e for e in self.expenses 
                       if e['date'].month == now.month and e['date'].year == now.year]
        elif period == "Bu yil":
            filtered = [e for e in self.expenses if e['date'].year == now.year]
        else:
            filtered = self.expenses
        
        # Kategoriya grafigi
        self.plot_category_chart(filtered)
        
        # Vaqt grafigi
        self.plot_time_chart(filtered, period)
        
    def plot_category_chart(self, expenses):
        for widget in self.category_chart_frame.winfo_children():
            widget.destroy()
        
        if not expenses:
            return
        
        fig = Figure(figsize=(5, 4), facecolor=self.colors['bg_medium'])
        ax = fig.add_subplot(111)
        
        category_totals = {}
        for exp in expenses:
            cat = exp['category']
            category_totals[cat] = category_totals.get(cat, 0) + exp['amount']
        
        categories = list(category_totals.keys())
        amounts = list(category_totals.values())
        
        colors_list = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#f7b731', '#5f27cd', 
                       '#00d2d3', '#ff9ff3', '#54a0ff']
        
        ax.pie(amounts, labels=categories, autopct='%1.1f%%',
              colors=colors_list[:len(categories)], startangle=90)
        
        ax.set_facecolor(self.colors['bg_medium'])
        
        canvas = FigureCanvasTkAgg(fig, self.category_chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
    def plot_time_chart(self, expenses, period):
        for widget in self.time_chart_frame.winfo_children():
            widget.destroy()
        
        if not expenses:
            return
        
        fig = Figure(figsize=(5, 4), facecolor=self.colors['bg_medium'])
        ax = fig.add_subplot(111)
        
        if period == "Bu hafta":
            # Hafta kunlari
            days = ['Dush', 'Sesh', 'Chor', 'Pay', 'Juma', 'Shan', 'Yak']
            day_totals = {i: 0 for i in range(7)}
            
            for exp in expenses:
                day_index = exp['date'].weekday()
                day_totals[day_index] += exp['amount']
            
            amounts = [day_totals[i] for i in range(7)]
            labels = days
            
        elif period == "Bu oy":
            # Oyning kunlari
            now = datetime.now()
            days_in_month = calendar.monthrange(now.year, now.month)[1]
            day_totals = {i: 0 for i in range(1, days_in_month + 1)}
            
            for exp in expenses:
                day_totals[exp['date'].day] += exp['amount']
            
            amounts = list(day_totals.values())
            labels = list(range(1, days_in_month + 1))
            
        elif period == "Bu yil":
            # Oylar
            months = ['Yan', 'Fev', 'Mar', 'Apr', 'May', 'Iyun', 
                     'Iyul', 'Avg', 'Sen', 'Okt', 'Noy', 'Dek']
            month_totals = {i: 0 for i in range(1, 13)}
            
            for exp in expenses:
                month_totals[exp['date'].month] += exp['amount']
            
            amounts = list(month_totals.values())
            labels = months
            
        else:
            # Yillar
            year_totals = {}
            for exp in expenses:
                year = exp['date'].year
                year_totals[year] = year_totals.get(year, 0) + exp['amount']
            
            sorted_years = sorted(year_totals.keys())
            amounts = [year_totals[y] for y in sorted_years]
            labels = sorted_years
        
        ax.bar(range(len(amounts)), amounts, color=self.colors['success'], alpha=0.7)
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=45 if len(labels) > 12 else 0)
        
        ax.set_facecolor(self.colors['bg_light'])
        ax.tick_params(colors=self.colors['text'])
        ax.spines['bottom'].set_color(self.colors['text'])
        ax.spines['top'].set_color(self.colors['text'])
        ax.spines['left'].set_color(self.colors['text'])
        ax.spines['right'].set_color(self.colors['text'])
        
        canvas = FigureCanvasTkAgg(fig, self.time_chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
    def save_budget(self):
        for cat, var in self.budget_vars.items():
            try:
                amount = float(var.get())
                self.budget[cat] = amount
            except ValueError:
                self.budget[cat] = 0
        
        self.save_data()
        messagebox.showinfo("Muvaffaqiyat", "Byudjet saqlandi!")
        
    def save_data(self):
        data = {
            'expenses': self.expenses,
            'budget': self.budget
        }
        with open(self.data_file, 'wb') as f:
            pickle.dump(data, f)
            
    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'rb') as f:
                    data = pickle.load(f)
                    self.expenses = data.get('expenses', [])
                    self.budget = data.get('budget', {})
            except:
                self.expenses = []
                self.budget = {}
        else:
            self.expenses = []
            self.budget = {}

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()