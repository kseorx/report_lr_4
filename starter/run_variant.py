"""Запускает неизменённый стенд с выбранной реализацией create_order."""
import importlib
import sys
from pathlib import Path

import services


VARIANTS = {
    "conditional": "services",
    "locking": "services_select_for_update",
}


def main():
    variant = sys.argv[1] if len(sys.argv) > 1 else "conditional"
    scenario = sys.argv[2] if len(sys.argv) > 2 else "balance"
    if variant not in VARIANTS:
        raise ValueError(f"Неизвестный вариант: {variant}")
    if scenario not in {"balance", "stock"}:
        raise ValueError(f"Неизвестный сценарий: {scenario}")

    implementation = importlib.import_module(VARIANTS[variant])
    services.create_order = implementation.create_order
    services.OutOfStockError = implementation.OutOfStockError
    services.InsufficientFundsError = implementation.InsufficientFundsError

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    race = importlib.import_module("race_stock" if scenario == "stock" else "race")
    race.main()


if __name__ == "__main__":
    main()
