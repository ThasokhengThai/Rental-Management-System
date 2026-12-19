import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import font as tkfont

from models.vehicle import Car, Motorcycle
from models.customer import Customer
from services.rental_system import RentalSystem

BG = "#eaf2ff"
SIDEBAR_BG = "#f0f6ff"
WHITE = "#ffffff"
SHADOW = "#d5e3f7"
BLUE = "#3f8cf0"
DARK = "#1d3b66"
ACCENT = "#2f6fd1"
GREY = "#8a97ad"
PILL_BG = "#e3ecff"
PILL_FG = "#2f5fb3"
READY_BG, READY_FG = "#e2f6e9", "#2e8b57"
OUT_BG, OUT_FG = "#fde8e0", "#d2603a"
FONT = "Segoe UI"


def round_rect(canvas, x1, y1, x2, y2, r, **kw):
    # A rectangle with rounded corners, drawn as a smoothed polygon.
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return canvas.create_polygon(pts, smooth=True, **kw)


# ------------------------------------------------------------------
# Small drawing widgets
# ------------------------------------------------------------------
class Banner(tk.Canvas):
    def __init__(self, parent, title, subtitle):
        super().__init__(parent, height=124, bg=BG, highlightthickness=0)
        self.title, self.subtitle = title, subtitle
        self.bind("<Configure>", self.draw)

    def draw(self, event=None):
        self.delete("all")
        w = self.winfo_width()
        round_rect(self, 4, 8, w - 4, 122, 28, fill=SHADOW, outline="")
        round_rect(self, 4, 2, w - 4, 114, 28, fill=BLUE, outline="")
        self.create_text(w / 2, 46, text=self.title, fill=WHITE, font=(FONT, 24, "bold"))
        self.create_text(w / 2, 84, text=self.subtitle, fill="#eaf3ff", font=(FONT, 12))


class MetricCard(tk.Canvas):
    def __init__(self, parent, label):
        super().__init__(parent, height=116, bg=BG, highlightthickness=0)
        self.label, self.value = label, "0"
        self.bind("<Configure>", self.draw)

    def set_value(self, value):
        self.value = str(value)
        self.draw()

    def draw(self, event=None):
        self.delete("all")
        w = self.winfo_width()
        round_rect(self, 4, 8, w - 4, 112, 22, fill=SHADOW, outline="")
        round_rect(self, 4, 4, w - 4, 106, 22, fill=WHITE, outline="")
        self.create_text(w / 2, 32, text=self.label, fill=ACCENT, font=(FONT, 12, "bold"))
        self.create_text(w / 2, 72, text=self.value, fill=DARK, font=(FONT, 24, "bold"))


def style_tree():
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview", rowheight=28, font=(FONT, 10), background=WHITE,
                    fieldbackground=WHITE, foreground=DARK, bordercolor=SHADOW)
    style.configure("Treeview.Heading", font=(FONT, 10, "bold"), background="#f3f7ff",
                    foreground=ACCENT, relief="flat")
    style.map("Treeview", background=[("selected", PILL_BG)], foreground=[("selected", DARK)])
    style.configure("Blue.TButton", font=(FONT, 10, "bold"), background=BLUE, foreground=WHITE,
                    padding=(14, 6), borderwidth=0)
    style.map("Blue.TButton", background=[("active", ACCENT)])


def make_tree(parent, columns, widths, height):
    frame = tk.Frame(parent, bg=BG)
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=height)
    for col, width in zip(columns, widths):
        tree.heading(col, text=col)
        tree.column(col, width=width, anchor="w")
    bar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=bar.set)
    tree.pack(side="left", fill="both", expand=True)
    bar.pack(side="right", fill="y")
    return frame, tree


def rentals_rows(rentals):
    rows = []
    for r in rentals:
        d = r.to_dict()
        rows.append((d["rental_id"], d["customer_name"], d["vehicle_num"], d["vehicle_name"],
                     d["days"], d["late_days"], f'{d["total_cost"]:.2f}', d["status"]))
    return rows


RENTAL_COLUMNS = ("rental_id", "customer", "vehicle_id", "vehicle", "days", "late_days", "total", "status")
RENTAL_WIDTHS = (80, 140, 90, 200, 60, 80, 90, 90)


def title_label(parent, text):
    return tk.Label(parent, text=text, bg=BG, fg=DARK, font=(FONT, 16, "bold"))


def open_form(app, title, fields, on_submit):
    # fields = [(key, label, options or None)]; on_submit(data) returns a message.
    win = tk.Toplevel(app)
    win.title(title)
    win.configure(bg=BG)
    win.transient(app)
    win.wait_visibility()
    win.grab_set()
    inputs = {}
    for i, (key, label, options) in enumerate(fields):
        tk.Label(win, text=label, bg=BG, fg=DARK, font=(FONT, 10)).grid(
            row=i, column=0, sticky="w", padx=(18, 8), pady=7)
        if options:
            widget = ttk.Combobox(win, values=options, state="readonly", width=30)
            widget.current(0)
        else:
            widget = ttk.Entry(win, width=33)
        widget.grid(row=i, column=1, padx=(0, 18), pady=7)
        inputs[key] = widget

    def submit():
        data = {k: w.get().strip() for k, w in inputs.items()}
        try:
            message = on_submit(data)
        except ValueError as e:
            messagebox.showerror("Error", str(e), parent=win)
            return
        win.destroy()
        messagebox.showinfo("Done", message, parent=app)
        app.refresh_all()

    ttk.Button(win, text="Save", style="Blue.TButton", command=submit).grid(
        row=len(fields), column=0, columnspan=2, pady=(10, 18))


# ------------------------------------------------------------------
# Pages
# ------------------------------------------------------------------
class DashboardPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        Banner(self, "Vehicle Rental Dashboard", "Manage cars, motorbikes, customers & bookings easily").pack(
            fill="x", pady=(0, 14))

        row = tk.Frame(self, bg=BG)
        row.pack(fill="x")
        self.cards = {}
        for i, key in enumerate(["Available Cars", "Available Motorcycles", "Active Rentals", "Total Revenue"]):
            row.columnconfigure(i, weight=1, uniform="metric")
            card = MetricCard(row, key)
            card.grid(row=0, column=i, sticky="ew", padx=6)
            self.cards[key] = card

        title_label(self, "Recent Rental Activity").pack(anchor="w", pady=(22, 8))
        frame, self.tree = make_tree(self, RENTAL_COLUMNS, RENTAL_WIDTHS, 6)
        frame.pack(fill="both", expand=True)

    def refresh(self):
        system = self.app.system
        vehicles = system.get_all_vehicles()
        stats = system.get_dashboard_stats()
        self.cards["Available Cars"].set_value(
            sum(1 for v in vehicles if isinstance(v, Car) and v.is_available))
        self.cards["Available Motorcycles"].set_value(
            sum(1 for v in vehicles if isinstance(v, Motorcycle) and v.is_available))
        self.cards["Active Rentals"].set_value(stats["active_rentals"])
        self.cards["Total Revenue"].set_value(f'${stats["total_revenue"]:,.2f}')

        self.tree.delete(*self.tree.get_children())
        for row in rentals_rows(list(reversed(system.get_all_rentals()))[:5]):
            self.tree.insert("", "end", values=row)


class FleetPage(tk.Frame):
    CARD_W, CARD_H, GAP = 270, 176, 18

    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        Banner(self, "Fleet", "Every car and motorbike, and whether it is ready to rent").pack(fill="x", pady=(0, 12))

        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", pady=(0, 10))
        tk.Label(bar, text="Search vehicles", bg=BG, fg=DARK, font=(FONT, 10)).pack(side="left")
        self.keyword = tk.StringVar()
        self.keyword.trace_add("write", lambda *a: self.draw_cards())
        ttk.Entry(bar, textvariable=self.keyword, width=34).pack(side="left", padx=10)
        ttk.Button(bar, text="+ Add vehicle", style="Blue.TButton", command=self.add_vehicle).pack(side="right")

        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        scroll = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.draw_cards())
        self.canvas.bind("<Enter>", self.bind_wheel)
        self.canvas.bind("<Leave>", self.unbind_wheel)

        self.f_name = tkfont.Font(family=FONT, size=13, weight="bold")
        self.f_small = tkfont.Font(family=FONT, size=9, weight="bold")

    def bind_wheel(self, event):
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-e.delta / 120), "units"))
        self.canvas.bind_all("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind_all("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))

    def unbind_wheel(self, event):
        for name in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.canvas.unbind_all(name)

    def refresh(self):
        self.draw_cards()

    def pill(self, x, y, text, bg, fg):
        width = self.f_small.measure(text) + 24
        round_rect(self.canvas, x, y, x + width, y + 26, 13, fill=bg, outline="")
        self.canvas.create_text(x + width / 2, y + 13, text=text, fill=fg, font=self.f_small)

    def draw_cards(self):
        c = self.canvas
        c.delete("all")
        vehicles = self.app.system.search_vehicles(self.keyword.get())
        width = max(c.winfo_width(), self.CARD_W)
        cols = max(1, (width + self.GAP) // (self.CARD_W + self.GAP))

        if not vehicles:
            c.create_text(20, 30, anchor="w", text="No vehicles match your search.", fill=GREY, font=(FONT, 11))

        for i, v in enumerate(vehicles):
            x = i % cols * (self.CARD_W + self.GAP) + 4
            y = i // cols * (self.CARD_H + self.GAP) + 4
            d = v.to_dict()
            round_rect(c, x, y + 4, x + self.CARD_W, y + self.CARD_H + 4, 22, fill=SHADOW, outline="")
            round_rect(c, x, y, x + self.CARD_W, y + self.CARD_H, 22, fill=WHITE, outline="")
            if d["type"] == "Car":
                tag = f'Car  ·  {d["extra"]} Seats'
            else:
                tag = f'Motorcycle  ·  {d["extra"]} cc'
            self.pill(x + 18, y + 16, tag, PILL_BG, PILL_FG)
            c.create_text(x + 18, y + 62, anchor="w", text=f"{v.brand} {v.model}", fill=ACCENT, font=self.f_name)
            c.create_text(x + 18, y + 90, anchor="w", text=f"ID: {v.num}", fill=GREY, font=(FONT, 9))
            c.create_text(x + 18, y + 116, anchor="w", text=f"${v.get_rent():,.2f} / day", fill=DARK, font=(FONT, 12, "bold"))
            if v.is_available:
                self.pill(x + 18, y + 138, "Ready to Rent", READY_BG, READY_FG)
            else:
                self.pill(x + 18, y + 138, "Currently Out", OUT_BG, OUT_FG)

        rows = (len(vehicles) + cols - 1) // cols
        c.configure(scrollregion=(0, 0, width, rows * (self.CARD_H + self.GAP) + 8))

    def add_vehicle(self):
        system = self.app.system

        def save(d):
            rent = float(d["rent"])
            extra = int(d["extra"])
            if d["type"] == "Car":
                system.add_vehicle(Car(d["num"], d["brand"], d["model"], rent, extra))
            else:
                system.add_vehicle(Motorcycle(d["num"], d["brand"], d["model"], rent, extra))
            return f'Vehicle {d["num"]} added.'

        open_form(self.app, "Add vehicle", [
            ("type", "Type", ["Car", "Motorcycle"]),
            ("num", "Vehicle ID / Plate", None),
            ("brand", "Brand", None),
            ("model", "Model", None),
            ("rent", "Daily rent ($)", None),
            ("extra", "Seat capacity (car) or engine CC (motorcycle)", None),
        ], save)


class RentalsPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        Banner(self, "Rentals", "Rent a vehicle, return it, and see every booking").pack(fill="x", pady=(0, 12))

        forms = tk.Frame(self, bg=BG)
        forms.pack(fill="x")
        forms.columnconfigure(0, weight=1, uniform="f")
        forms.columnconfigure(1, weight=1, uniform="f")

        # ---- rent form ----
        rent = tk.LabelFrame(forms, text=" Rent a vehicle ", bg=BG, fg=DARK, font=(FONT, 11, "bold"), padx=14, pady=8)
        rent.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.rental_id = tk.StringVar()
        self.field(rent, 0, "Rental ID", ttk.Entry(rent, textvariable=self.rental_id, width=30))
        self.customer_cb = self.field(rent, 1, "Customer", ttk.Combobox(rent, state="readonly", width=28))
        self.vehicle_cb = self.field(rent, 2, "Vehicle (available only)", ttk.Combobox(rent, state="readonly", width=28))
        self.days = tk.StringVar(value="1")
        self.field(rent, 3, "Number of days", ttk.Spinbox(rent, from_=1, to=365, textvariable=self.days, width=28))
        ttk.Button(rent, text="Rent vehicle", style="Blue.TButton", command=self.rent).grid(
            row=4, column=0, columnspan=2, sticky="w", pady=(8, 2))

        # ---- return form ----
        back = tk.LabelFrame(forms, text=" Return a vehicle ", bg=BG, fg=DARK, font=(FONT, 11, "bold"), padx=14, pady=8)
        back.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self.active_cb = self.field(back, 0, "Active rental", ttk.Combobox(back, state="readonly", width=34))
        self.late = tk.StringVar(value="0")
        self.field(back, 1, "Late days (0 if on time)", ttk.Spinbox(back, from_=0, to=365, textvariable=self.late, width=34))
        ttk.Button(back, text="Return vehicle", style="Blue.TButton", command=self.return_vehicle).grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(8, 2))

        title_label(self, "All rentals").pack(anchor="w", pady=(16, 8))
        frame, self.tree = make_tree(self, RENTAL_COLUMNS, RENTAL_WIDTHS, 6)
        frame.pack(fill="both", expand=True)

        self.customer_map, self.vehicle_map, self.active_map = {}, {}, {}

    def field(self, parent, row, label, widget):
        tk.Label(parent, text=label, bg=BG, fg=DARK, font=(FONT, 10)).grid(row=row, column=0, sticky="w", pady=5)
        widget.grid(row=row, column=1, sticky="w", padx=(12, 0), pady=5)
        return widget

    def next_rental_id(self):
        n = len(self.app.system.get_all_rentals()) + 1
        while self.app.system.find_rental(f"R{n:03d}") is not None:
            n += 1
        return f"R{n:03d}"

    def refresh(self):
        system = self.app.system
        self.rental_id.set(self.next_rental_id())

        self.customer_map = {f"{c.customer_id} · {c.name}": c.customer_id for c in system.get_all_customers()}
        self.customer_cb["values"] = list(self.customer_map)
        self.customer_cb.set(next(iter(self.customer_map), ""))

        self.vehicle_map = {f"{v.num} · {v.brand} {v.model}": v.num
                            for v in system.get_all_vehicles() if v.is_available}
        self.vehicle_cb["values"] = list(self.vehicle_map)
        self.vehicle_cb.set(next(iter(self.vehicle_map), ""))

        self.active_map = {f"{r.rental_id} · {r.customer.name} · {r.vehicle.brand} {r.vehicle.model}": r.rental_id
                           for r in system.get_all_rentals() if r.status == "Active"}
        self.active_cb["values"] = list(self.active_map)
        self.active_cb.set(next(iter(self.active_map), ""))

        self.tree.delete(*self.tree.get_children())
        for row in rentals_rows(system.get_all_rentals()):
            self.tree.insert("", "end", values=row)

    def rent(self):
        try:
            rental = self.app.system.rent_vehicle(
                self.rental_id.get().strip(),
                self.customer_map.get(self.customer_cb.get(), ""),
                self.vehicle_map.get(self.vehicle_cb.get(), ""),
                int(self.days.get()))
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return
        messagebox.showinfo("Rented", f"Rented! Total cost: ${rental.total_cost:,.2f}")
        self.app.refresh_all()

    def return_vehicle(self):
        try:
            final_cost = self.app.system.return_vehicle(
                self.active_map.get(self.active_cb.get(), ""), int(self.late.get()))
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return
        messagebox.showinfo("Returned", f"Returned! Final cost: ${final_cost:,.2f}")
        self.late.set("0")
        self.app.refresh_all()


class CustomersPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        Banner(self, "Customers", "Everyone who can rent from you").pack(fill="x", pady=(0, 12))

        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", pady=(0, 10))
        ttk.Button(bar, text="+ Add customer", style="Blue.TButton", command=self.add_customer).pack(side="right")

        frame, self.tree = make_tree(self, ("customer_id", "name", "phone", "license_no"), (120, 220, 160, 160), 12)
        frame.pack(fill="both", expand=True)

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for c in self.app.system.get_all_customers():
            self.tree.insert("", "end", values=(c.customer_id, c.name, c.get_phone(), c.get_license_no()))

    def add_customer(self):
        system = self.app.system

        def save(d):
            system.add_customer(Customer(d["id"], d["name"], d["phone"], d["id_card"], d["license"]))
            return f'Customer {d["name"]} added.'

        open_form(self.app, "Add customer", [
            ("id", "Customer ID", None),
            ("name", "Full name", None),
            ("phone", "Phone", None),
            ("id_card", "National ID / Passport", None),
            ("license", "Driver license (leave blank if none)", None),
        ], save)


# ------------------------------------------------------------------
# Main window
# ------------------------------------------------------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BlueRide Rental UI")
        self.geometry("1180x760")
        self.minsize(980, 640)
        self.configure(bg=BG)
        style_tree()

        # Loads the saved data on start, and saves after every change.
        self.system = RentalSystem()
        self.add_sample_data()

        self.build_sidebar()
        self.content = tk.Frame(self, bg=BG)
        self.content.pack(side="left", fill="both", expand=True, padx=26, pady=22)

        self.pages = {}
        for name, cls in [("Dashboard", DashboardPage), ("Fleet", FleetPage),
                          ("Rentals", RentalsPage), ("Customers", CustomersPage)]:
            page = cls(self.content, self)
            page.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.pages[name] = page
        self.show("Dashboard")

    def add_sample_data(self):
        # Starter sample data, only added the very first time (when nothing is saved yet)
        s = self.system
        if s.get_all_vehicles() or s.get_all_customers():
            return
        s.add_vehicle(Car("C01", "Toyota", "Camry", 45, 5))
        s.add_vehicle(Car("C02", "Porsche", "Taycan", 150, 4))
        s.add_vehicle(Car("C03", "VW", "Camper Van", 95, 6))
        s.add_vehicle(Car("C04", "Suzuki", "Jimny Sierra 4x4", 50, 4))
        s.add_vehicle(Motorcycle("M01", "Honda", "Click", 10, 125))
        s.add_vehicle(Motorcycle("M02", "Vespa", "Primavera Pastel", 20, 125))
        s.add_vehicle(Motorcycle("M03", "Royal Enfield", "Classic 350", 28, 350))
        s.add_vehicle(Motorcycle("M04", "Honda", "Super Cub C125", 16, 125))
        s.add_vehicle(Motorcycle("M05", "Yamaha", "NMAX", 22, 155))
        s.add_customer(Customer("CU01", "Sokha", "012345678", "ID-112233", "DL-1001"))
        s.add_customer(Customer("CU02", "Dara", "098765432", "ID-445566"))
        s.add_customer(Customer("CU03", "Lucas Martin", "077889900", "P-987654"))

    def build_sidebar(self):
        side = tk.Frame(self, bg=SIDEBAR_BG, width=250)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        card = tk.Canvas(side, width=210, height=130, bg=SIDEBAR_BG, highlightthickness=0)
        card.pack(padx=20, pady=(28, 16))
        round_rect(card, 3, 7, 207, 127, 24, fill=SHADOW, outline="")
        round_rect(card, 3, 3, 207, 121, 24, fill=WHITE, outline="")
        card.create_text(105, 34, text="☁  💙", font=(FONT, 20), fill=BLUE)
        card.create_text(105, 72, text="BlueRide UI", font=(FONT, 15, "bold"), fill=DARK)
        card.create_text(105, 98, text="Fleet & Booking Portal", font=(FONT, 10), fill=BLUE)

        tk.Label(side, text="Navigation", bg=SIDEBAR_BG, fg=GREY, font=(FONT, 10)).pack(anchor="w", padx=26, pady=(8, 4))
        self.nav = {}
        for name in ["Dashboard", "Fleet", "Rentals", "Customers"]:
            label = tk.Label(side, text=name, bg=SIDEBAR_BG, fg=DARK, font=(FONT, 12), anchor="w",
                             padx=18, pady=8, cursor="hand2")
            label.pack(fill="x", padx=16, pady=2)
            label.bind("<Button-1>", lambda e, n=name: self.show(n))
            self.nav[name] = label

    def show(self, name):
        for key, label in self.nav.items():
            label.configure(bg=WHITE if key == name else SIDEBAR_BG,
                            fg=ACCENT if key == name else DARK,
                            font=(FONT, 12, "bold" if key == name else "normal"))
        self.current = name
        self.pages[name].refresh()
        self.pages[name].tkraise()

    def refresh_all(self):
        for page in self.pages.values():
            page.refresh()


if __name__ == "__main__":
    App().mainloop()