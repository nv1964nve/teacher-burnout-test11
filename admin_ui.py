"""Панель администратора: таблица результатов и экспорт в Excel."""

from __future__ import annotations

import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk

from config import ADMIN_PASSWORD
from database import get_display_columns, init_db
from export_excel import export_to_excel


class AdminApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Администратор — результаты тестирования")
        self.geometry("1280x640")
        self.minsize(1000, 500)

        init_db()
        if not self._authenticate():
            self.destroy()
            return

        self.display_columns = get_display_columns()
        self._build_ui()
        self._load_data()

    def _authenticate(self) -> bool:
        pwd = simpledialog.askstring(
            "Вход администратора",
            "Введите пароль администратора:",
            show="*",
            parent=self,
        )
        if pwd is None:
            return False
        if pwd != ADMIN_PASSWORD:
            messagebox.showerror("Доступ запрещён", "Неверный пароль.")
            return False
        return True

    def _build_ui(self) -> None:
        toolbar = ttk.Frame(self, padding=8)
        toolbar.pack(fill="x")
        ttk.Button(toolbar, text="Обновить", command=self._load_data).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Экспорт в Excel (20 граф)", command=self._export).pack(side="left", padx=4)

        table_frame = ttk.Frame(self, padding=8)
        table_frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(
            table_frame,
            columns=[c[0] for c in self.display_columns],
            show="headings",
            height=22,
        )
        for key, title in self.display_columns:
            self.tree.heading(key, text=title)
            if key == "full_name":
                width = 200
            elif key == "id":
                width = 50
            elif key.startswith("block"):
                width = 70
            elif key in ("burnout_symptoms_summary", "burnout_symptoms_blocks"):
                width = 180
            else:
                width = 120
            anchor = "w" if key in ("full_name", "burnout_symptoms_blocks", "burnout_symptoms_summary") else "center"
            self.tree.column(key, width=width, anchor=anchor, stretch=False)

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

    def _load_data(self) -> None:
        from database import fetch_all

        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in fetch_all():
            values = []
            for key, _ in self.display_columns:
                val = row[key]
                if key == "general_index" and not val:
                    val = "—"
                values.append(val)
            self.tree.insert("", "end", values=values)

    def _export(self) -> None:
        default_name = f"rezultaty_testa_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        path = filedialog.asksaveasfilename(
            parent=self,
            title="Сохранить Excel",
            defaultextension=".xlsx",
            initialfile=default_name,
            filetypes=[("Excel", "*.xlsx")],
        )
        if not path:
            return
        try:
            count = export_to_excel(Path(path))
            messagebox.showinfo("Экспорт", f"Сохранено записей: {count}\n\n{path}")
        except Exception as exc:
            messagebox.showerror("Ошибка экспорта", str(exc))


def run_admin() -> None:
    app = AdminApp()
    if app.winfo_exists():
        app.mainloop()
