"""Вариант 1 для задания 2: пессимистическая блокировка строк."""
from sqlalchemy import select
from models import User, Product, Order

class OutOfStockError(Exception): pass
class InsufficientFundsError(Exception): pass

def create_order(session, user_id, product_id):
    with session.begin():
        user = session.execute(
            select(User).where(User.id == user_id).with_for_update()
        ).scalar_one_or_none()
        if user is None:
            raise LookupError("Пользователь не найден")

        product = session.execute(
            select(Product).where(Product.id == product_id).with_for_update()
        ).scalar_one_or_none()
        if product is None:
            raise LookupError("Товар не найден")
        if product.stock <= 0:
            raise OutOfStockError("Товара нет в наличии")
        if user.balance < product.price:
            raise InsufficientFundsError("Недостаточно средств")

        user.balance -= product.price
        product.stock -= 1
        session.add(Order(
            user_id=user_id,
            product_id=product_id,
            amount=product.price,
        ))
