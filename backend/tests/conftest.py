import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from datetime import timedelta

from app.database import Base, get_db
from app.main import app
from app.models.user import User, UserRole
from app.models.product import Product
from app.utils.security import get_password_hash, create_access_token

# In-memory SQLite database for test isolation
TEST_DATABASE_URL = "sqlite:///:memory:"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)

@pytest.fixture
def db_session():
    connection = test_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def admin_user(db_session):
    user = User(
        full_name="Test Admin",
        email="testadmin@goodspace.com",
        hashed_password=get_password_hash("AdminPass123!"),
        role=UserRole.ADMIN
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def admin_headers(admin_user):
    token = create_access_token({"sub": admin_user.email, "role": admin_user.role.value, "user_id": admin_user.id})
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def customer_user(db_session):
    user = User(
        full_name="Test Customer",
        email="testcustomer@goodspace.com",
        hashed_password=get_password_hash("CustomerPass123!"),
        role=UserRole.CUSTOMER
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def customer_headers(customer_user):
    token = create_access_token({"sub": customer_user.email, "role": customer_user.role.value, "user_id": customer_user.id})
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def sample_products(db_session):
    products = [
        Product(
            id="test-prod-01",
            name="Boucle Armchair",
            category="Living Room",
            description="Comfortable modern lounge armchair in textured boucle",
            price=24999.0,
            formatted_price="₹24,999",
            image="/images/products/chair.jpg",
            in_stock=True,
            rating=4.8
        ),
        Product(
            id="test-prod-02",
            name="Oak Desk Organizer",
            category="Workspace",
            description="Solid wood desk tray for pens and accessories",
            price=3499.0,
            formatted_price="₹3,499",
            image="/images/products/desk.jpg",
            in_stock=True,
            rating=4.5
        ),
        Product(
            id="test-prod-03",
            name="Ceramic Dinner Plate Set",
            category="Kitchen & Dining",
            description="Handmade stoneware dinner plates set of four",
            price=4999.0,
            formatted_price="₹4,999",
            image="/images/products/plates.jpg",
            in_stock=False,
            rating=4.2
        ),
    ]
    for p in products:
        db_session.add(p)
    db_session.commit()
    return products
