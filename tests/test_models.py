import pytest
from sqlalchemy.orm import Session
from app.models import User, RoleEnum
from app.database import engine

@pytest.fixture(scope="function")
def db_session():
    session = Session(bind=engine)
    # Clean up tables before each test
    session.query(User).filter_by(email="lecturer@test.ua").delete()
    session.commit()
    yield session
    session.close()

def test_create_user(db_session):
    lecturer = User(
        full_name="Test Lecturer",
        email="lecturer@test.ua",
        password_hash="hash123",
    )
    db_session.add(lecturer)
    db_session.commit()
    found = db_session.query(User).filter_by(email="lecturer@test.ua").first()
    assert found is not None
    assert found.role == RoleEnum.viewer

