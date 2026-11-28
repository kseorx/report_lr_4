"""Add non-negative balance and stock checks.

Revision ID: 0001_nonnegative
Revises:
Create Date: 2026-11-29
"""
from alembic import op
from sqlalchemy import inspect

revision = "0001_nonnegative"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    user_checks = {
        item["name"] for item in inspector.get_check_constraints("users")
    }
    product_checks = {
        item["name"] for item in inspector.get_check_constraints("products")
    }
    if "ck_users_balance_nonnegative" not in user_checks:
        with op.batch_alter_table("users") as batch_op:
            batch_op.create_check_constraint(
                "ck_users_balance_nonnegative",
                "balance >= 0",
            )
    if "ck_products_stock_nonnegative" not in product_checks:
        with op.batch_alter_table("products") as batch_op:
            batch_op.create_check_constraint(
                "ck_products_stock_nonnegative",
                "stock >= 0",
            )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    if "ck_products_stock_nonnegative" in {
        item["name"] for item in inspector.get_check_constraints("products")
    }:
        with op.batch_alter_table("products") as batch_op:
            batch_op.drop_constraint("ck_products_stock_nonnegative", type_="check")
    if "ck_users_balance_nonnegative" in {
        item["name"] for item in inspector.get_check_constraints("users")
    }:
        with op.batch_alter_table("users") as batch_op:
            batch_op.drop_constraint("ck_users_balance_nonnegative", type_="check")
