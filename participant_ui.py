"""Интерфейс участника тестирования (84 вопроса)."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from config import BLOCK_TITLES, NUM_QUESTIONS
from database import init_db, insert_result
from scoring import calculate_results, flatten_questions


class ParticipantApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Тестирование преподавателей")
        self.geometry("900x620")
        self.minsize(760, 540)
        self.configure(bg="#f4f6f8")

        init_db()
        self.questions = flatten_questions()
        self.answers: list[bool | None] = [None] * len(self.questions)
        self.current_index = 0
        self.full_name = ""

        self._build_styles()
        self._show_registration()

    def _build_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"), background="#f4f6f8")
        style.configure("Meta.TLabel", font=("Segoe UI", 11), foreground="#555", background="#f4f6f8")
        style.configure("Yes.TButton", font=("Segoe UI", 14, "bold"), padding=12)
        style.configure("No.TButton", font=("Segoe UI", 14, "bold"), padding=12)

    def _clear_body(self) -> None:
        for child in self.winfo_children():
            child.destroy()

    def _show_registration(self) -> None:
        self._clear_body()
        frame = ttk.Frame(self, padding=30)
        frame.pack(expand=True, fill="both")

        ttk.Label(frame, text="Регистрация участника", style="Title.TLabel").pack(anchor="w", pady=(0, 16))
        ttk.Label(
            frame,
            text="Введите фамилию, имя и отчество полностью:",
            style="Meta.TLabel",
        ).pack(anchor="w", pady=(0, 8))

        self.name_var = tk.StringVar()
        entry = ttk.Entry(frame, textvariable=self.name_var, font=("Segoe UI", 12), width=55)
        entry.pack(fill="x", ipady=6)
        entry.focus_set()

        ttk.Label(
            frame,
            text=f"Тест содержит {NUM_QUESTIONS} вопросов (12 блоков).",
            style="Meta.TLabel",
        ).pack(anchor="w", pady=(12, 0))

        ttk.Button(frame, text="Начать тестирование", command=self._start_test).pack(anchor="e", pady=24)
        self.bind("<Return>", lambda _e: self._start_test())

    def _start_test(self) -> None:
        name = self.name_var.get().strip()
        if len(name.split()) < 2:
            messagebox.showwarning(
                "Проверка данных",
                "Укажите фамилию, имя и отчество полностью (минимум фамилия и имя).",
            )
            return
        self.full_name = name
        self.current_index = 0
        self._show_question()

    def _show_question(self) -> None:
        self._clear_body()
        q = self.questions[self.current_index]
        q_num = q["number"]
        block_title = BLOCK_TITLES[q["block"]]

        header = ttk.Frame(self, padding=(24, 16, 24, 8))
        header.pack(fill="x")
        ttk.Label(
            header,
            text=f"Вопрос {q_num} из {NUM_QUESTIONS}",
            style="Title.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            header,
            text=f"Блок {q['block']}: {block_title}",
            style="Meta.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        progress = ttk.Progressbar(
            header,
            maximum=NUM_QUESTIONS,
            value=q_num,
            length=400,
        )
        progress.pack(anchor="w", pady=(8, 0))

        card = tk.Frame(self, bg="#ffffff", highlightbackground="#d0d7de", highlightthickness=1)
        card.pack(fill="both", expand=True, padx=24, pady=8)

        inner = tk.Frame(card, bg="#ffffff", padx=28, pady=24)
        inner.pack(fill="both", expand=True)

        tk.Label(
            inner,
            text=q["text"],
            font=("Segoe UI", 13),
            bg="#ffffff",
            fg="#1f2328",
            wraplength=760,
            justify="left",
        ).pack(anchor="w", fill="x")

        btn_row = ttk.Frame(self, padding=20)
        btn_row.pack(fill="x")

        ttk.Button(btn_row, text="← Назад", command=self._prev_question).pack(side="left")
        ttk.Button(btn_row, text="Да", style="Yes.TButton", command=lambda: self._answer(True)).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(btn_row, text="Нет", style="No.TButton", command=lambda: self._answer(False)).pack(
            side="right"
        )

    def _prev_question(self) -> None:
        if self.current_index > 0:
            self.current_index -= 1
            self._show_question()

    def _answer(self, value: bool) -> None:
        self.answers[self.current_index] = value
        if self.current_index < len(self.questions) - 1:
            self.current_index += 1
            self._show_question()
        else:
            self._confirm_finish()

    def _confirm_finish(self) -> None:
        if messagebox.askyesno("Завершить тест?", "Завершить тест?", icon="question"):
            self._finish_test()
        else:
            self._show_question()

    def _finish_test(self) -> None:
        if any(a is None for a in self.answers):
            messagebox.showerror("Ошибка", "Не на все вопросы дан ответ.")
            return

        data = calculate_results(self.answers)
        insert_result(self.full_name, data)

        lines = ["Баллы по блокам:"]
        for i in range(1, 13):
            lines.append(f"  {i}. {BLOCK_TITLES[i]}: {data[f'block{i}']}")
        lines.append("")
        lines.append(f"Общая сумма: {data['total']} баллов")
        lines.append("")
        lines.append(data["participant_message"])

        messagebox.showinfo("Результаты тестирования", "\n".join(lines))
        self.destroy()


def run_participant() -> None:
    app = ParticipantApp()
    app.mainloop()
