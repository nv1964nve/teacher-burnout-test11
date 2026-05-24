"""Веб-приложение тестирования преподавателей (участник и администратор)."""

from __future__ import annotations

import io
import os
import secrets
from functools import wraps

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)

from config import ADMIN_PASSWORD, BLOCK_TITLES, NUM_QUESTIONS
from database import fetch_all, get_display_columns, init_db, insert_result
from export_excel import export_to_excel
from scoring import calculate_results, flatten_questions

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(32))

QUESTIONS = flatten_questions()


@app.before_request
def _ensure_db() -> None:
    init_db()


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)

    return wrapped


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["POST"])
def register():
    full_name = request.form.get("full_name", "").strip()
    if len(full_name.split()) < 2:
        flash("Укажите фамилию, имя и отчество полностью (минимум фамилия и имя).", "error")
        return redirect(url_for("index"))
    session.clear()
    session["full_name"] = full_name
    session["answers"] = [None] * NUM_QUESTIONS
    session["step"] = 0
    return redirect(url_for("question", n=1))


@app.route("/test/<int:n>", methods=["GET", "POST"])
def question(n: int):
    if "full_name" not in session:
        return redirect(url_for("index"))
    if n < 1 or n > NUM_QUESTIONS:
        return redirect(url_for("question", n=1))

    answers: list = session.get("answers", [None] * NUM_QUESTIONS)

    if request.method == "POST":
        ans = request.form.get("answer")
        if ans not in ("yes", "no"):
            flash("Выберите ответ «Да» или «Нет».", "error")
        else:
            answers[n - 1] = ans == "yes"
            session["answers"] = answers
            if n < NUM_QUESTIONS:
                return redirect(url_for("question", n=n + 1))
            return redirect(url_for("confirm_finish"))

    q = QUESTIONS[n - 1]
    return render_template(
        "question.html",
        q=q,
        n=n,
        total=NUM_QUESTIONS,
        block_title=BLOCK_TITLES[q["block"]],
        progress=int(n / NUM_QUESTIONS * 100),
    )


@app.route("/confirm")
def confirm_finish():
    if "full_name" not in session:
        return redirect(url_for("index"))
    return render_template("confirm.html", total=NUM_QUESTIONS)


@app.route("/finish", methods=["POST"])
def finish():
    if "full_name" not in session:
        return redirect(url_for("index"))
    if request.form.get("confirm") != "yes":
        return redirect(url_for("question", n=NUM_QUESTIONS))

    answers = session.get("answers", [])
    if any(a is None for a in answers):
        flash("Не на все вопросы дан ответ.", "error")
        return redirect(url_for("question", n=1))

    data = calculate_results(answers)
    insert_result(session["full_name"], data)
    session.pop("answers", None)
    return render_template("result.html", data=data, full_name=session["full_name"])


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if request.form.get("password") == os.environ.get("ADMIN_PASSWORD", ADMIN_PASSWORD):
            session["admin"] = True
            return redirect(url_for("admin_dashboard"))
        flash("Неверный пароль.", "error")
    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("admin_login"))


@app.route("/admin")
@admin_required
def admin_dashboard():
    rows = fetch_all()
    columns = get_display_columns()
    return render_template("admin.html", rows=rows, columns=columns)


@app.route("/admin/export")
@admin_required
def admin_export():
    import tempfile
    from pathlib import Path

    with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    export_to_excel(tmp_path)
    data = tmp_path.read_bytes()
    tmp_path.unlink(missing_ok=True)
    return send_file(
        io.BytesIO(data),
        as_attachment=True,
        download_name="rezultaty_testa.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
