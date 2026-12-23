import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3, csv
from pathlib import Path
from datetime import date

APP_TITLE = "Garage Management Pro"
DB_FILE = Path(__file__).with_name("garage_management_pro.db")

# Each dropdown reads live data from its master table. Stored values are database IDs.
SECTIONS = {
    "customers": {
        "label": "Customers", "table": "customers",
        "columns": ["customer_name", "phone", "email", "address"],
        "fields": [
            ("customer_name", "Customer Name", "text", ""),
            ("phone", "Mobile Number", "text", ""),
            ("email", "Email", "text", ""),
            ("address", "Address", "text", "")
        ], "required": ["customer_name"]
    },
    "mechanics": {
        "label": "Mechanics / Staff", "table": "mechanics",
        "columns": ["name", "phone", "specialization", "monthly_salary"],
        "fields": [
            ("name", "Mechanic / Staff Name", "text", ""),
            ("phone", "Mobile Number", "text", ""),
            ("specialization", "Specialization", "text", ""),
            ("monthly_salary", "Monthly Salary", "number", "0")
        ], "required": ["name"]
    },
    "service_types": {
        "label": "Service Types", "table": "service_types",
        "columns": ["service_name", "default_labour_charge", "description"],
        "fields": [
            ("service_name", "Service Name", "text", ""),
            ("default_labour_charge", "Default Labour Charge", "number", "0"),
            ("description", "Description", "text", "")
        ], "required": ["service_name"]
    },
    "vehicles": {
        "label": "Vehicles", "table": "vehicles",
        "columns": ["registration_no", "make_model", "customer_id", "phone"],
        "fields": [
            ("registration_no", "Registration Number", "text", ""),
            ("make_model", "Make / Model", "text", ""),
            ("customer_id", "Customer", "combo:customers", ""),
            ("phone", "Vehicle Contact Number", "text", "")
        ], "required": ["registration_no", "customer_id"]
    },
    "parts": {
        "label": "Spare Parts Inventory", "table": "parts",
        "columns": ["part_name", "part_code", "stock", "purchase_price", "selling_price", "gst_rate"],
        "fields": [
            ("part_name", "Part Name", "text", ""),
            ("part_code", "Part Code", "text", ""),
            ("stock", "Available Stock", "integer", "0"),
            ("purchase_price", "Purchase Price (₹)", "number", "0"),
            ("selling_price", "Selling Price (₹)", "number", "0"),
            ("gst_rate", "GST Rate (%)", "number", "18")
        ], "required": ["part_name"]
    },
    "jobs": {
        "label": "Service Job Cards", "table": "jobs",
        "columns": ["job_no", "job_date", "customer_id", "vehicle_id", "mechanic_id", "service_type_id", "complaint", "status", "estimated_amount"],
        "fields": [
            ("job_no", "Job Card Number", "text", ""),
            ("job_date", "Job Date (YYYY-MM-DD)", "text", date.today().isoformat()),
            ("customer_id", "Customer", "combo:customers", ""),
            ("vehicle_id", "Vehicle", "combo:vehicles", ""),
            ("mechanic_id", "Assigned Mechanic", "combo:mechanics", ""),
            ("service_type_id", "Service Type", "combo:service_types", ""),
            ("complaint", "Customer Complaint / Work Details", "text", ""),
            ("status", "Job Status", "choice:Open|In Progress|Waiting for Parts|Completed|Delivered", "Open"),
            ("estimated_amount", "Estimated Amount (₹)", "number", "0")
        ], "required": ["job_no", "customer_id", "vehicle_id"]
    },
    "parts_usage": {
        "label": "Parts Consumption", "table": "parts_usage",
        "columns": ["job_id", "part_id", "quantity", "unit_price", "line_total"],
        "fields": [
            ("job_id", "Job Card", "combo:jobs", ""),
            ("part_id", "Spare Part", "combo:parts", ""),
            ("quantity", "Quantity", "integer", "1"),
            ("unit_price", "Unit Selling Price (₹)", "number", "0")
        ], "required": ["job_id", "part_id", "quantity"]
    },
    "invoices": {
        "label": "GST Invoices", "table": "invoices",
        "columns": ["invoice_no", "invoice_date", "job_id", "customer_id", "vehicle_id", "labour_charge", "parts_amount", "discount", "gst_rate", "gst_amount", "grand_total", "payment_status"],
        "fields": [
            ("invoice_no", "Invoice Number", "text", ""),
            ("invoice_date", "Invoice Date (YYYY-MM-DD)", "text", date.today().isoformat()),
            ("job_id", "Job Card", "combo:jobs", ""),
            ("customer_id", "Customer", "combo:customers", ""),
            ("vehicle_id", "Vehicle", "combo:vehicles", ""),
            ("labour_charge", "Labour Charge (₹)", "number", "0"),
            ("parts_amount", "Parts Amount (₹)", "number", "0"),
            ("discount", "Discount (₹)", "number", "0"),
            ("gst_rate", "GST Rate (%)", "number", "18")
        ], "required": ["invoice_no", "job_id", "customer_id"]
    },
    "payments": {
        "label": "Payment Collection", "table": "payments",
        "columns": ["receipt_no", "payment_date", "invoice_id", "customer_id", "amount", "mode", "reference_no"],
        "fields": [
            ("receipt_no", "Receipt Number", "text", ""),
            ("payment_date", "Payment Date (YYYY-MM-DD)", "text", date.today().isoformat()),
            ("invoice_id", "Invoice", "combo:invoices", ""),
            ("customer_id", "Customer", "combo:customers", ""),
            ("amount", "Payment Amount (₹)", "number", "0"),
            ("mode", "Payment Mode", "choice:Cash|UPI|Card|Bank Transfer|Cheque", "Cash"),
            ("reference_no", "Transaction / Cheque Reference", "text", "")
        ], "required": ["receipt_no", "invoice_id", "customer_id", "amount"]
    },
    "expenses": {
        "label": "Expenses", "table": "expenses",
        "columns": ["expense_date", "category", "description", "amount", "paid_to"],
        "fields": [
            ("expense_date", "Expense Date (YYYY-MM-DD)", "text", date.today().isoformat()),
            ("category", "Category", "choice:Rent|Electricity|Salary|Tools|Other", "Other"),
            ("description", "Description", "text", ""),
            ("amount", "Amount (₹)", "number", "0"),
            ("paid_to", "Paid To", "text", "")
        ], "required": ["expense_date", "category", "amount"]
    }
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY, customer_name TEXT NOT NULL, phone TEXT, email TEXT, address TEXT);
CREATE TABLE IF NOT EXISTS mechanics(id INTEGER PRIMARY KEY, name TEXT NOT NULL, phone TEXT, specialization TEXT, monthly_salary REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS service_types(id INTEGER PRIMARY KEY, service_name TEXT NOT NULL, default_labour_charge REAL DEFAULT 0, description TEXT);
CREATE TABLE IF NOT EXISTS vehicles(id INTEGER PRIMARY KEY, registration_no TEXT NOT NULL UNIQUE, make_model TEXT, customer_id INTEGER, phone TEXT);
CREATE TABLE IF NOT EXISTS parts(id INTEGER PRIMARY KEY, part_name TEXT NOT NULL, part_code TEXT, stock INTEGER DEFAULT 0, purchase_price REAL DEFAULT 0, selling_price REAL DEFAULT 0, gst_rate REAL DEFAULT 18);
CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY, job_no TEXT NOT NULL UNIQUE, job_date TEXT, customer_id INTEGER, vehicle_id INTEGER, mechanic_id INTEGER, service_type_id INTEGER, complaint TEXT, status TEXT, estimated_amount REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS parts_usage(id INTEGER PRIMARY KEY, job_id INTEGER, part_id INTEGER, quantity INTEGER, unit_price REAL, line_total REAL);
CREATE TABLE IF NOT EXISTS invoices(id INTEGER PRIMARY KEY, invoice_no TEXT NOT NULL UNIQUE, invoice_date TEXT, job_id INTEGER, customer_id INTEGER, vehicle_id INTEGER, labour_charge REAL DEFAULT 0, parts_amount REAL DEFAULT 0, discount REAL DEFAULT 0, gst_rate REAL DEFAULT 18, gst_amount REAL DEFAULT 0, grand_total REAL DEFAULT 0, payment_status TEXT DEFAULT 'Pending');
CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY, receipt_no TEXT NOT NULL UNIQUE, payment_date TEXT, invoice_id INTEGER, customer_id INTEGER, amount REAL, mode TEXT, reference_no TEXT);
CREATE TABLE IF NOT EXISTS expenses(id INTEGER PRIMARY KEY, expense_date TEXT, category TEXT, description TEXT, amount REAL, paid_to TEXT);
"""

DISPLAY_SQL = {
    "vehicles": """SELECT v.id,v.registration_no,v.make_model,
        COALESCE(c.customer_name,'') AS customer_id,v.phone
        FROM vehicles v LEFT JOIN customers c ON c.id=v.customer_id ORDER BY v.id DESC""",
    "jobs": """SELECT j.id,j.job_no,j.job_date,COALESCE(c.customer_name,'') AS customer_id,
        COALESCE(v.registration_no,'') AS vehicle_id,COALESCE(m.name,'') AS mechanic_id,
        COALESCE(s.service_name,'') AS service_type_id,j.complaint,j.status,j.estimated_amount
        FROM jobs j LEFT JOIN customers c ON c.id=j.customer_id LEFT JOIN vehicles v ON v.id=j.vehicle_id
        LEFT JOIN mechanics m ON m.id=j.mechanic_id LEFT JOIN service_types s ON s.id=j.service_type_id ORDER BY j.id DESC""",
    "parts_usage": """SELECT u.id,COALESCE(j.job_no,'') AS job_id,COALESCE(p.part_name,'') AS part_id,
        u.quantity,u.unit_price,u.line_total FROM parts_usage u
        LEFT JOIN jobs j ON j.id=u.job_id LEFT JOIN parts p ON p.id=u.part_id ORDER BY u.id DESC""",
    "invoices": """SELECT i.id,i.invoice_no,i.invoice_date,COALESCE(j.job_no,'') AS job_id,
        COALESCE(c.customer_name,'') AS customer_id,COALESCE(v.registration_no,'') AS vehicle_id,
        i.labour_charge,i.parts_amount,i.discount,i.gst_rate,i.gst_amount,i.grand_total,i.payment_status
        FROM invoices i LEFT JOIN jobs j ON j.id=i.job_id LEFT JOIN customers c ON c.id=i.customer_id
        LEFT JOIN vehicles v ON v.id=i.vehicle_id ORDER BY i.id DESC""",
    "payments": """SELECT p.id,p.receipt_no,p.payment_date,COALESCE(i.invoice_no,'') AS invoice_id,
        COALESCE(c.customer_name,'') AS customer_id,p.amount,p.mode,p.reference_no
        FROM payments p LEFT JOIN invoices i ON i.id=p.invoice_id LEFT JOIN customers c ON c.id=p.customer_id ORDER BY p.id DESC"""
}

class GarageApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1390x820")
        self.minsize(1100, 680)
        self.configure(bg="#f3f6fb")
        self.db = sqlite3.connect(DB_FILE)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript(SCHEMA)
        self.db.commit()
        self.trees, self.searchvars, self.dashboard_values = {}, {}, {}
        self.style()
        self.build()
        self.refresh_all()
        self.protocol("WM_DELETE_WINDOW", self.close)

    def style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("Treeview", rowheight=29, font=("Segoe UI", 9), background="white", fieldbackground="white")
        s.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#e8eef6", foreground="#17263d")
        s.configure("TNotebook", background="#f3f6fb", borderwidth=0)
        s.configure("TNotebook.Tab", padding=(12, 8), font=("Segoe UI", 9, "bold"))
        s.configure("TButton", padding=6, font=("Segoe UI", 9))

    def build(self):
        header = tk.Frame(self, bg="#17263d", height=84)
        header.pack(fill="x")
        tk.Label(header, text="GARAGE MANAGEMENT PRO", bg="#17263d", fg="white",
                 font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=24, pady=(13, 0))
        tk.Label(header, text="Connected customers • vehicles • job cards • inventory • GST billing",
                 bg="#17263d", fg="#cbd8e8", font=("Segoe UI", 9)).pack(anchor="w", padx=26)
        dash = tk.Frame(self, bg="#f3f6fb")
        dash.pack(fill="x", padx=16, pady=12)
        metrics = [("Customers", "customers"), ("Vehicles", "vehicles"), ("Open Jobs", "jobs"),
                   ("Spare Parts", "parts"), ("Invoices", "invoices"), ("Expenses", "expenses")]
        for title, key in metrics:
            card = tk.Frame(dash, bg="white", padx=14, pady=10, highlightbackground="#e0e7ef", highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=4)
            tk.Label(card, text=title, bg="white", fg="#66758a", font=("Segoe UI", 9)).pack(anchor="w")
            val = tk.Label(card, text="0", bg="white", fg="#17263d", font=("Segoe UI", 18, "bold"))
            val.pack(anchor="w")
            self.dashboard_values[key] = val
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=16, pady=(0, 14))
        for key, spec in SECTIONS.items():
            frame = tk.Frame(self.tabs, bg="#f3f6fb")
            self.tabs.add(frame, text=spec["label"])
            self.build_section(key, frame, spec)

    def build_section(self, key, frame, spec):
        top = tk.Frame(frame, bg="#f3f6fb")
        top.pack(fill="x", pady=(8, 10))
        tk.Label(top, text=spec["label"], bg="#f3f6fb", fg="#17263d",
                 font=("Segoe UI", 14, "bold")).pack(side="left")
        actions = tk.Frame(top, bg="#f3f6fb")
        actions.pack(side="right")
        for caption, color, fn in [
            ("+ Add New", "#1d6f55", lambda k=key: self.add_record(k)),
            ("Edit Selected", "#2563a6", lambda k=key: self.edit_record(k)),
            ("Delete", "#b64242", lambda k=key: self.delete_record(k)),
            ("Export CSV", "#53657d", lambda k=key: self.export_csv(k))
        ]:
            tk.Button(actions, text=caption, command=fn, bg=color, fg="white",
                      relief="flat", padx=10, pady=6).pack(side="left", padx=3)
        search = tk.Frame(frame, bg="white", padx=10, pady=8)
        search.pack(fill="x", pady=(0, 7))
        tk.Label(search, text="Search", bg="white", fg="#53657d").pack(side="left")
        var = tk.StringVar()
        ttk.Entry(search, textvariable=var, width=36).pack(side="left", padx=10)
        var.trace_add("write", lambda *_a, k=key: self.populate(k))
        cols = spec["columns"]
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        labels = spec.get("labels") or {}
        for c in cols:
            tree.heading(c, text=labels.get(c, c.replace("_", " ").title()))
            tree.column(c, width=135, minwidth=90, anchor="w")
        sy = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        sx = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        tree.pack(side="top", fill="both", expand=True)
        sx.pack(side="bottom", fill="x")
        sy.place(relx=1.0, rely=0.20, relheight=0.78, anchor="ne")
        self.trees[key], self.searchvars[key] = tree, var

    def query_rows(self, key):
        if key in DISPLAY_SQL:
            return self.db.execute(DISPLAY_SQL[key]).fetchall()
        spec = SECTIONS[key]
        return self.db.execute(
            f"SELECT id,{','.join(spec['columns'])} FROM {spec['table']} ORDER BY id DESC"
        ).fetchall()

    def populate(self, key):
        tree = self.trees[key]
        tree.delete(*tree.get_children())
        q = self.searchvars[key].get().strip().lower()
        for row in self.query_rows(key):
            vals = [row[c] if c in row.keys() and row[c] is not None else "" for c in SECTIONS[key]["columns"]]
            if not q or q in " ".join(map(str, vals)).lower():
                tree.insert("", "end", iid=str(row["id"]), values=vals)

    def combo_options(self, source):
        if source == "customers":
            rows = self.db.execute("SELECT id,customer_name FROM customers ORDER BY customer_name").fetchall()
            return [(f"{r['customer_name']}  [#{r['id']}]", r["id"]) for r in rows]
        if source == "vehicles":
            rows = self.db.execute("SELECT id,registration_no,make_model FROM vehicles ORDER BY registration_no").fetchall()
            return [(f"{r['registration_no']} - {r['make_model'] or ''} [#{r['id']}]", r["id"]) for r in rows]
        if source == "mechanics":
            rows = self.db.execute("SELECT id,name FROM mechanics ORDER BY name").fetchall()
            return [(f"{r['name']} [#{r['id']}]", r["id"]) for r in rows]
        if source == "service_types":
            rows = self.db.execute("SELECT id,service_name FROM service_types ORDER BY service_name").fetchall()
            return [(f"{r['service_name']} [#{r['id']}]", r["id"]) for r in rows]
        if source == "jobs":
            rows = self.db.execute("SELECT id,job_no FROM jobs ORDER BY id DESC").fetchall()
            return [(f"{r['job_no']} [#{r['id']}]", r["id"]) for r in rows]
        if source == "parts":
            rows = self.db.execute("SELECT id,part_name,stock,selling_price FROM parts ORDER BY part_name").fetchall()
            return [(f"{r['part_name']} (Stock {r['stock']}, ₹{r['selling_price']}) [#{r['id']}]", r["id"]) for r in rows]
        if source == "invoices":
            rows = self.db.execute("SELECT id,invoice_no,grand_total FROM invoices ORDER BY id DESC").fetchall()
            return [(f"{r['invoice_no']} (₹{r['grand_total']}) [#{r['id']}]", r["id"]) for r in rows]
        return []

    def fields_dialog(self, key, record=None):
        spec = SECTIONS[key]
        dlg = tk.Toplevel(self)
        dlg.title(("Edit " if record else "Add ") + spec["label"])
        dlg.geometry("540x690")
        dlg.minsize(480, 480)
        dlg.transient(self)
        dlg.grab_set()
        outer = tk.Frame(dlg, bg="white")
        outer.pack(fill="both", expand=True)
        canvas = tk.Canvas(outer, bg="white", highlightthickness=0)
        scroll = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        body = tk.Frame(canvas, bg="white", padx=22, pady=16)
        win = canvas.create_window((0, 0), window=body, anchor="nw")
        body.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(win, width=e.width))
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        widgets, combo_maps = {}, {}

        for field, label, kind, default in spec["fields"]:
            tk.Label(body, text=label, bg="white", fg="#26384f",
                     font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(9, 3))
            current = record[field] if record and field in record.keys() and record[field] is not None else default
            if kind.startswith("combo:"):
                source = kind.split(":", 1)[1]
                options = self.combo_options(source)
                values = [x[0] for x in options]
                cb = ttk.Combobox(body, values=values, state="readonly")
                mapping = {display: value for display, value in options}
                selected = next((display for display, value in options if str(value) == str(current)), "")
                cb.set(selected)
                cb.pack(fill="x", ipady=4)
                widgets[field], combo_maps[field] = cb, mapping
            elif kind.startswith("choice:"):
                values = kind.split(":", 1)[1].split("|")
                cb = ttk.Combobox(body, values=values, state="readonly")
                cb.set(str(current) if str(current) in values else values[0])
                cb.pack(fill="x", ipady=4)
                widgets[field] = cb
            else:
                ent = ttk.Entry(body)
                ent.pack(fill="x", ipady=5)
                ent.insert(0, str(current))
                widgets[field] = ent

        if key == "parts_usage":
            def fill_part_price(_event=None):
                display = widgets["part_id"].get()
                part_id = combo_maps["part_id"].get(display)
                if part_id:
                    row = self.db.execute("SELECT selling_price FROM parts WHERE id=?", (part_id,)).fetchone()
                    widgets["unit_price"].delete(0, "end")
                    widgets["unit_price"].insert(0, str(row["selling_price"] or 0))
            widgets["part_id"].bind("<<ComboboxSelected>>", fill_part_price)

        if key == "invoices":
            def fill_invoice_defaults(_event=None):
                job_id = combo_maps["job_id"].get(widgets["job_id"].get())
                if job_id:
                    job = self.db.execute("SELECT customer_id,vehicle_id,estimated_amount FROM jobs WHERE id=?", (job_id,)).fetchone()
                    for field, value in [("customer_id", job["customer_id"]), ("vehicle_id", job["vehicle_id"]), ("labour_charge", job["estimated_amount"] or 0)]:
                        if field in combo_maps:
                            display = next((d for d, v in combo_maps[field].items() if v == value), "")
                            widgets[field].set(display)
                        elif field in widgets:
                            widgets[field].delete(0, "end")
                            widgets[field].insert(0, str(value or 0))
                    parts = self.db.execute("SELECT COALESCE(SUM(line_total),0) AS total FROM parts_usage WHERE job_id=?", (job_id,)).fetchone()
                    widgets["parts_amount"].delete(0, "end")
                    widgets["parts_amount"].insert(0, str(parts["total"] or 0))
            widgets["job_id"].bind("<<ComboboxSelected>>", fill_invoice_defaults)

        def save():
            data = {}
            for field, label, kind, default in spec["fields"]:
                raw = widgets[field].get().strip()
                if kind.startswith("combo:"):
                    data[field] = combo_maps[field].get(raw)
                else:
                    data[field] = raw
            missing = [f for f in spec.get("required", []) if data.get(f) in (None, "")]
            if missing:
                messagebox.showwarning("Required", "Please fill: " + ", ".join(missing), parent=dlg)
                return
            try:
                for field, label, kind, default in spec["fields"]:
                    if kind in ("number", "integer"):
                        val = float(data[field] or 0)
                        if val < 0:
                            raise ValueError(label + " cannot be negative.")
                        if kind == "integer" and not val.is_integer():
                            raise ValueError(label + " must be a whole number.")
                        data[field] = int(val) if kind == "integer" else val
                if key in ("customers", "mechanics", "service_types", "vehicles", "jobs", "invoices", "payments") and any(
                    f in data and data[f] is None for f, _, kind, _ in spec["fields"] if kind.startswith("combo:")
                ):
                    raise ValueError("Please select a valid dropdown option. Add the required master record first.")

                if key == "parts_usage":
                    self.save_parts_usage(data, record)
                elif key == "invoices":
                    taxable = max(0, float(data["labour_charge"] or 0) + float(data["parts_amount"] or 0) - float(data["discount"] or 0))
                    gst = taxable * float(data["gst_rate"] or 0) / 100
                    data.update(gst_amount=round(gst, 2), grand_total=round(taxable + gst, 2), payment_status="Pending")
                    self.save_data(key, data, record)
                elif key == "payments":
                    self.save_payment(data, record)
                else:
                    self.save_data(key, data, record)
                dlg.destroy()
                self.refresh_all()
            except Exception as ex:
                messagebox.showerror("Save Error", str(ex), parent=dlg)

        tk.Button(body, text="Save Record", command=save, bg="#1d6f55", fg="white",
                  relief="flat", font=("Segoe UI", 10, "bold"), padx=20, pady=9).pack(pady=22)

    def save_data(self, key, data, record=None):
        table = SECTIONS[key]["table"]
        if record:
            cols = list(data)
            self.db.execute(f"UPDATE {table} SET " + ",".join(f"{c}=?" for c in cols) + " WHERE id=?",
                            [data[c] for c in cols] + [record["id"]])
        else:
            cols = list(data)
            self.db.execute(f"INSERT INTO {table} (" + ",".join(cols) + ") VALUES (" + ",".join("?" for _ in cols) + ")",
                            [data[c] for c in cols])
        self.db.commit()

    def save_parts_usage(self, data, record=None):
        part = self.db.execute("SELECT stock FROM parts WHERE id=?", (data["part_id"],)).fetchone()
        if not part:
            raise ValueError("Selected spare part was not found.")
        old_qty = 0
        if record:
            old = self.db.execute("SELECT part_id,quantity FROM parts_usage WHERE id=?", (record["id"],)).fetchone()
            if old:
                if old["part_id"] == data["part_id"]:
                    available = int(part["stock"] or 0) + int(old["quantity"] or 0)
                else:
                    available = int(part["stock"] or 0)
                    self.db.execute("UPDATE parts SET stock=stock+? WHERE id=?", (old["quantity"], old["part_id"]))
                if data["quantity"] > available:
                    raise ValueError(f"Insufficient stock. Available: {available}")
                self.db.execute("UPDATE parts SET stock=stock-? WHERE id=?", (data["quantity"], data["part_id"]))
        else:
            if data["quantity"] > int(part["stock"] or 0):
                raise ValueError(f"Insufficient stock. Available: {part['stock']}")
            self.db.execute("UPDATE parts SET stock=stock-? WHERE id=?", (data["quantity"], data["part_id"]))
        data["line_total"] = round(data["quantity"] * float(data["unit_price"] or 0), 2)
        self.save_data("parts_usage", data, record)

    def save_payment(self, data, record=None):
        invoice = self.db.execute("SELECT grand_total FROM invoices WHERE id=?", (data["invoice_id"],)).fetchone()
        if not invoice:
            raise ValueError("Select a valid invoice.")
        self.save_data("payments", data, record)
        paid = self.db.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE invoice_id=?", (data["invoice_id"],)).fetchone()[0]
        status = "Paid" if paid >= invoice["grand_total"] else ("Part Paid" if paid > 0 else "Pending")
        self.db.execute("UPDATE invoices SET payment_status=? WHERE id=?", (status, data["invoice_id"]))
        self.db.commit()

    def add_record(self, key):
        if key in ("vehicles", "jobs", "parts_usage", "invoices", "payments") and key == "vehicles" and not self.db.execute("SELECT 1 FROM customers LIMIT 1").fetchone():
            messagebox.showinfo("Add Customer First", "Please add a customer before adding a vehicle.")
            return
        self.fields_dialog(key)

    def selected_record(self, key):
        sel = self.trees[key].selection()
        if not sel:
            messagebox.showinfo("Select Record", "Please select a record first.")
            return None
        return self.db.execute(f"SELECT * FROM {SECTIONS[key]['table']} WHERE id=?", (int(sel[0]),)).fetchone()

    def edit_record(self, key):
        row = self.selected_record(key)
        if row:
            self.fields_dialog(key, row)

    def delete_record(self, key):
        row = self.selected_record(key)
        if not row or not messagebox.askyesno("Confirm Delete", "Delete selected record? This may affect linked records."):
            return
        try:
            if key == "parts_usage":
                self.db.execute("UPDATE parts SET stock=stock+? WHERE id=?", (row["quantity"], row["part_id"]))
            if key == "payments":
                inv_id = row["invoice_id"]
                self.db.execute("DELETE FROM payments WHERE id=?", (row["id"],))
                if inv_id:
                    inv = self.db.execute("SELECT grand_total FROM invoices WHERE id=?", (inv_id,)).fetchone()
                    paid = self.db.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE invoice_id=?", (inv_id,)).fetchone()[0]
                    if inv:
                        status = "Paid" if paid >= inv["grand_total"] else ("Part Paid" if paid > 0 else "Pending")
                        self.db.execute("UPDATE invoices SET payment_status=? WHERE id=?", (status, inv_id))
            else:
                self.db.execute(f"DELETE FROM {SECTIONS[key]['table']} WHERE id=?", (row["id"],))
            self.db.commit()
            self.refresh_all()
        except Exception as ex:
            self.db.rollback()
            messagebox.showerror("Delete Error", str(ex))

    def export_csv(self, key):
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile=key + ".csv",
                                            filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        rows = self.query_rows(key)
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(SECTIONS[key]["columns"])
            for row in rows:
                writer.writerow([row[c] if c in row.keys() else "" for c in SECTIONS[key]["columns"]])
        messagebox.showinfo("Export", "CSV exported successfully.")

    def refresh_all(self):
        for key in SECTIONS:
            self.populate(key)
        for key, table in [("customers","customers"),("vehicles","vehicles"),("jobs","jobs"),("parts","parts"),("invoices","invoices"),("expenses","expenses")]:
            count = self.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            self.dashboard_values[key].config(text=str(count))
        open_jobs = self.db.execute("SELECT COUNT(*) FROM jobs WHERE status NOT IN ('Completed','Delivered')").fetchone()[0]
        self.dashboard_values["jobs"].config(text=str(open_jobs))

    def close(self):
        try:
            self.db.close()
        finally:
            self.destroy()

if __name__ == "__main__":
    app = GarageApp()
    app.mainloop()
