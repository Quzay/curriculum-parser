import pytest
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

load_dotenv()
# Set TEST_DATABASE_URL before importing app modules
# This ensures tests use isolated test database
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg2://postgres:root@localhost:5432/test_curriculum_db"
)
os.environ["DATABASE_URL"] = TEST_DATABASE_URL

from api import create_app
from app.database import Base, engine


@pytest.fixture(scope='session', autouse=True)
def setup_test_db():
    """
    Setup isolated test database.
    
    Creates all tables before tests, drops them after.
    Uses separate database (test_curriculum_db) to avoid affecting development data.
    """
    print(f"\n[TEST] Using test database: {TEST_DATABASE_URL}")
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    yield
    
    # Clean up: drop all views and tables after tests
    with engine.connect() as conn:
        # Drop materialized views
        result = conn.execute(text(
            "SELECT matviewname FROM pg_matviews WHERE schemaname = 'public';"
        ))
        for row in result:
            conn.execute(text(f"DROP MATERIALIZED VIEW IF EXISTS {row[0]} CASCADE;"))
        
        # Drop regular views
        result = conn.execute(text(
            "SELECT table_name FROM information_schema.views WHERE table_schema = 'public';"
        ))
        for row in result:
            conn.execute(text(f"DROP VIEW IF EXISTS {row[0]} CASCADE;"))
        
        conn.commit()
    
    # Drop all tables
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    return app

@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db_session():
    """
    Create a fresh database session for each test.
    
    Automatically rolls back changes after each test.
    """
    from app.database import SessionLocal
    session = SessionLocal()
    
    yield session
    
    session.rollback()
    session.close()


@pytest.fixture
def auth_headers(client, db_session):
    """
    Create auth headers with a valid JWT token for testing protected endpoints.
    """
    import uuid
    from api.auth import hash_password, generate_token
    from app.models import User
    
    # Create test user with unique email
    unique_email = f"etl_test_user_{uuid.uuid4().hex[:8]}@test.com"
    test_user = User(
        full_name="ETL Test User",
        email=unique_email,
        password_hash=hash_password("testpass123")
    )
    db_session.add(test_user)
    db_session.commit()
    
    # Generate token
    token = generate_token(
        user_id=test_user.id,
        email=test_user.email,
        role=test_user.role.value,
    )
    
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def admin_auth_header(db_session):
    import uuid
    from app.models import User, RoleEnum
    from api.auth import hash_password, generate_token

    admin = User(
        full_name="Test Admin",
        email=f"admin_{uuid.uuid4().hex[:8]}@test.com",
        password_hash=hash_password("testadminpass"),
        role=RoleEnum.admin
    )

    db_session.add(admin)
    db_session.commit()

    token = generate_token(
        user_id=admin.id,
        email=admin.email,
        role=admin.role.value
    )

    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def lecturer_auth_header(db_session):
    import uuid
    from app.models import User, RoleEnum
    from api.auth import hash_password, generate_token

    lecturer = User(
        full_name="Test Lecturer",
        email=f"lecturer_{uuid.uuid4().hex[:8]}@test.com",
        password_hash=hash_password("testpass123"),
        role=RoleEnum.lecturer
    )

    db_session.add(lecturer)
    db_session.commit()

    token = generate_token(
        user_id=lecturer.id,
        email=lecturer.email,
        role=lecturer.role.value
    )

    return {"Authorization": f"Bearer {token}"}