from datetime import date
from pathlib import Path

import ctypes
import subprocess
import sys


def show_startup_error(message):
    ctypes.windll.user32.MessageBoxW(None, message, "DỰ ĐOÁN GIÁ Ô TÔ CŨ", 0x10)


def select_gui_environment():
    if sys.platform != "win32":
        return

    app_dir = Path(__file__).resolve().parent
    environment = app_dir / ".venv-gui"
    if Path(sys.prefix).resolve() == environment.resolve():
        return

    pythonw = environment / "Scripts" / "pythonw.exe"
    if not pythonw.is_file():
        show_startup_error(
        )
        raise SystemExit(1)

    try:
        subprocess.Popen([str(pythonw), str(Path(__file__).resolve())], cwd=app_dir)
    except OSError as error:
        show_startup_error(f"Không thể mở Python của GUI. {error}")
        raise SystemExit(1) from error
    raise SystemExit(0)


if __name__ == "__main__":
    select_gui_environment()

import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np
import pandas as pd

from model_utils import load_model

APP_DIR = Path(__file__).resolve().parent
BG = "#eef2f7"
INK = "#172946"
MUTED = "#4e6078"
ACCENT = "#1d53c6"


def make_car(values):
    try:
        year = int(values["manufacturing_year"].strip())
    except ValueError:
        raise ValueError("Năm sản xuất phải là số nguyên, ví dụ 2019.") from None
    if not 1886 <= year <= date.today().year + 1:
        raise ValueError("Năm sản xuất nằm ngoài khoảng hợp lệ.")

    try:
        mileage = int(values["kms_driven"].strip())
    except ValueError:
        raise ValueError("Số km phải là số nguyên, ví dụ 45000.") from None
    if mileage < 0 or mileage >= 2_147_483_647:
        raise ValueError("Số km đã đi nằm ngoài khoảng hợp lệ.")

    row = {name: value.strip() for name, value in values.items()}
    if any(not value for value in row.values()):
        raise ValueError("Hãy điền đủ thông tin xe.")
    row["manufacturing_year"] = year
    row["kms_driven"] = mileage
    return row


class PriceApp:
    def __init__(self, root, model, config):
        self.root = root
        self.model = model
        self.config = config
        self.values = {}
        self.result = tk.StringVar(value="—")
        self.notice = tk.StringVar()
        self.manufacturers = sorted(config["models_by_manufacturer"], key=str.casefold)

        root.title("DỰ ĐOÁN GIÁ Ô TÔ CŨ")
        root.geometry("780x680")
        root.minsize(690, 640)
        root.configure(bg=BG)

        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TCombobox", padding=7, font=("Segoe UI", 11))
        style.configure("TEntry", padding=8, font=("Segoe UI", 11))
        style.configure("Predict.TButton", background=ACCENT, foreground="white",
                        padding=(18, 10), font=("Segoe UI", 11, "bold"))
        style.map("Predict.TButton", background=[("active", "#1741a0")])
        style.configure("Example.TButton", padding=(12, 10), font=("Segoe UI", 10))

        outer = tk.Frame(root, bg=BG)
        outer.pack(fill="both", expand=True, padx=32, pady=24)
        tk.Label(outer, text="DỰ ĐOÁN GIÁ Ô TÔ CŨ", bg=BG, fg=INK,
                 font=("Segoe UI", 26, "bold"), anchor="w").pack(fill="x")
        tk.Label(outer, text="Mô hình: " + config["model_name"], bg=BG, fg=MUTED,
                 font=("Segoe UI", 11), anchor="w").pack(fill="x", pady=(2, 16))

        form = tk.Frame(outer, bg="white", padx=18, pady=14)
        form.pack(fill="x")
        form.columnconfigure((0, 1), weight=1, uniform="field")
        self.manufacturer_box = self.field(form, "Hãng xe", "Manufacturer", 0, 0,
                                            self.manufacturers)
        self.model_box = self.field(form, "Dòng xe", "Model", 0, 1, [])
        self.year_entry = self.field(form, "Năm sản xuất", "manufacturing_year", 1, 0)
        self.field(form, "Số km đã đi", "kms_driven", 1, 1)
        self.field(form, "Hộp số", "transmission", 2, 0, config["options"]["transmission"])
        self.field(form, "Nhiên liệu", "fuel_type", 2, 1, config["options"]["fuel_type"])
        self.field(form, "Loại xe", "Category", 3, 0, config["options"]["Category"])

        actions = tk.Frame(outer, bg=BG)
        actions.pack(fill="x", pady=12)
        ttk.Button(actions, text="Dự đoán giá", style="Predict.TButton",
                   command=self.predict).pack(side="left")
        ttk.Button(actions, text="Điền xe mẫu", style="Example.TButton",
                   command=self.fill_example).pack(side="left", padx=8)
        tk.Label(actions, textvariable=self.notice, bg=BG, fg=MUTED, justify="left",
                 wraplength=310, font=("Segoe UI", 9)).pack(side="left", padx=6)

        card = tk.Frame(outer, bg="#dfeafe", padx=18, pady=10)
        card.pack(fill="x")
        tk.Label(card, text="GIÁ ƯỚC TÍNH", bg="#dfeafe", fg=MUTED,
                 font=("Segoe UI", 10, "bold"), anchor="w").pack(fill="x")
        tk.Label(card, textvariable=self.result, bg="#dfeafe", fg=INK,
                 font=("Segoe UI", 26, "bold"), anchor="w").pack(fill="x")
        tk.Label(card, text="Theo đơn vị giá trong tập dữ liệu", bg="#dfeafe", fg=MUTED,
                 font=("Segoe UI", 9), anchor="w").pack(fill="x")

        self.manufacturer_box.bind("<<ComboboxSelected>>", self.update_models)
        for value in self.values.values():
            value.trace_add("write", self.clear_result)
        root.bind("<Return>", lambda event: self.predict())
        self.fill_example()

    def field(self, parent, label, key, row, col, options=None):
        frame = tk.Frame(parent, bg="white")
        frame.grid(row=row, column=col, sticky="ew", padx=7, pady=5)
        tk.Label(frame, text=label, bg="white", fg=INK, anchor="w",
                 font=("Segoe UI", 10, "bold")).pack(fill="x", pady=(0, 3))
        value = tk.StringVar()
        self.values[key] = value
        if options is None:
            widget = ttk.Entry(frame, textvariable=value)
        else:
            widget = ttk.Combobox(frame, textvariable=value, values=options, state="readonly")
        widget.pack(fill="x")
        return widget

    def clear_result(self, *_):
        self.result.set("—")
        self.notice.set("")

    def update_models(self, event=None):
        options = self.config["models_by_manufacturer"].get(
            self.values["Manufacturer"].get(), []
        )
        self.model_box.configure(values=options)
        if self.values["Model"].get() not in options:
            self.values["Model"].set(options[0] if options else "")

    def fill_example(self):
        manufacturer = "TOYOTA" if "TOYOTA" in self.manufacturers else self.manufacturers[0]
        self.values["Manufacturer"].set(manufacturer)
        self.update_models()
        models = self.config["models_by_manufacturer"][manufacturer]
        self.values["Model"].set("Corolla" if "Corolla" in models else models[0])
        self.values["manufacturing_year"].set("2019")
        self.values["kms_driven"].set("45000")
        defaults = {"transmission": "Manual", "fuel_type": "Petrol", "Category": "Sedan"}
        for name, default in defaults.items():
            options = self.config["options"][name]
            self.values[name].set(default if default in options else options[0])

    def predict(self):
        try:
            row = make_car({name: value.get() for name, value in self.values.items()})
            frame = pd.DataFrame([row], columns=self.config["features"])
            price = float(self.model.predict(frame)[0])
            if not np.isfinite(price):
                raise ValueError("Không thể tính giá cho bộ thông tin này.")
        except ValueError as error:
            self.clear_result()
            messagebox.showwarning("Kiểm tra thông tin xe", str(error), parent=self.root)
            return

        formatted = f"{price:,.2f}".translate(str.maketrans(",.", ".,"))
        self.result.set(formatted)
        if not self.config["year_min"] <= row["manufacturing_year"] <= self.config["year_max"]:
            self.notice.set("Năm xe nằm ngoài phạm vi dữ liệu huấn luyện.")
        elif row["kms_driven"] > self.config["mileage_max"]:
            self.notice.set("Số km vượt phạm vi dữ liệu huấn luyện.")
        else:
            self.notice.set("")


def main():
    root = tk.Tk()
    root.withdraw()
    try:
        model, config = load_model(APP_DIR)
    except (OSError, ValueError) as error:
        messagebox.showerror("Không thể mở mô hình", str(error), parent=root)
        root.destroy()
        return

    PriceApp(root, model, config)
    root.deiconify()
    root.mainloop()


if __name__ == "__main__":
    main()
