"""Краткая проверка CHECK-ограничений для ЛР №4."""
import os
import sys
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

STARTER_DIR = os.path.join(os.path.dirname(__file__), "starter")
sys.path.insert(0, STARTER_DIR)

from db import SessionLocal
from models import User, Product


def demonstrate_rejection():
    with SessionLocal() as session:
        user = session.scalar(select(User).order_by(User.id))
        product = session.scalar(select(Product).order_by(Product.id))
        if user is None or product is None:
            raise RuntimeError("Сначала запустите starter/setup.py")
        user_id, balance = user.id, user.balance
        product_id, stock = product.id, product.stock

    try:
        with SessionLocal.begin() as session:
            user = session.get(User, user_id)
            user.balance = Decimal("-1.00")
            session.flush()
    except IntegrityError as exc:
        print("БД отказала в отрицательном балансе:", type(exc.orig).__name__)
    else:
        raise AssertionError("Отрицательный баланс был принят")

    try:
        with SessionLocal.begin() as session:
            product = session.get(Product, product_id)
            product.stock = -1
            session.flush()
    except IntegrityError as exc:
        print("БД отказала в отрицательном остатке:", type(exc.orig).__name__)
    else:
        raise AssertionError("Отрицательный остаток был принят")

    with SessionLocal() as session:
        actual_balance = session.get(User, user_id).balance
        actual_stock = session.get(Product, product_id).stock
        if actual_balance != balance or actual_stock != stock:
            raise AssertionError("Данные изменились после отката")
        print(
            "Состояние после откатов:",
            "balance=", actual_balance,
            "stock=", actual_stock,
        )


if __name__ == "__main__":
    demonstrate_rejection()
