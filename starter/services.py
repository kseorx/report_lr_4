"""Итоговая реализация: атомарное условное изменение строк.

Проверка баланса и остатка связана с изменением на уровне одного SQL-оператора
для каждой таблицы. Конфликтирующая транзакция получает отказ или повторяет чтение
после завершения другой транзакции.
"""
from sqlalchemy import update
from models import User, Product, Order

class OutOfStockError(Exception): pass
class InsufficientFundsError(Exception): pass

def create_order(session, user_id, product_id):
    with session.begin():
        product = session.get(Product, product_id)
        if product is None:
            raise LookupError("Товар не найден")

        user_result = session.execute(
            update(User)
            .where(User.id == user_id)
            .where(User.balance >= product.price)
            .values(balance=User.balance - product.price)
        )
        if user_result.rowcount == 0:
            user = session.get(User, user_id)
            if user is None:
                raise LookupError("Пользователь не найден")
            raise InsufficientFundsError("Недостаточно средств")

        stock_result = session.execute(
            update(Product)
            .where(Product.id == product_id)
            .where(Product.stock > 0)
            .values(stock=Product.stock - 1)
        )
        if stock_result.rowcount == 0:
            raise OutOfStockError("Товара нет в наличии")

        session.add(Order(
            user_id=user_id,
            product_id=product_id,
            amount=product.price,
        ))
