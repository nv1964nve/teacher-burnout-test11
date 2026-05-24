"""
Тестирование преподавателей на профессиональное выгорание.

Запуск:
  py main.py              — режим участника
  py main.py --admin      — панель администратора
"""

from __future__ import annotations

import argparse
import sys


def main() -> None:
    parser = argparse.ArgumentParser(description="Тестирование преподавателей")
    parser.add_argument(
        "--admin",
        action="store_true",
        help="Открыть панель администратора (таблица и экспорт в Excel)",
    )
    args = parser.parse_args()

    if args.admin:
        from admin_ui import run_admin

        run_admin()
    else:
        from participant_ui import run_participant

        run_participant()


if __name__ == "__main__":
    main()
    sys.exit(0)
