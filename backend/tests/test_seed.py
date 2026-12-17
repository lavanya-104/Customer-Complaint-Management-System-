import pytest
from app.db.seed_data import seed_all_data
from app.models.product import Product
from app.models.user import User
from app.models.customer import Customer
from app.models.order import Order
from app.models.complaint import Complaint

def test_seed_idempotency(db_session):
    """
    Verify that running seed_all_data multiple times in the same session
    is completely idempotent and never duplicates records or raises errors.
    """
    # First seed run
    summary1 = seed_all_data(db_session)
    assert summary1["products_created"] > 0
    assert summary1["admins_created"] > 0
    assert summary1["customers_created"] > 0
    assert summary1["orders_created"] > 0
    assert summary1["complaints_created"] > 0

    initial_prod_count = db_session.query(Product).count()
    initial_user_count = db_session.query(User).count()
    initial_cust_count = db_session.query(Customer).count()
    initial_order_count = db_session.query(Order).count()
    initial_complaint_count = db_session.query(Complaint).count()

    # Second seed run (must skip all already-existing records)
    summary2 = seed_all_data(db_session)
    assert summary2["products_created"] == 0
    assert summary2["admins_created"] == 0
    assert summary2["customers_created"] == 0
    assert summary2["orders_created"] == 0
    assert summary2["complaints_created"] == 0

    assert db_session.query(Product).count() == initial_prod_count
    assert db_session.query(User).count() == initial_user_count
    assert db_session.query(Customer).count() == initial_cust_count
    assert db_session.query(Order).count() == initial_order_count
    assert db_session.query(Complaint).count() == initial_complaint_count
