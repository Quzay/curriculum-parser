"""
Integration tests for Users change role

Tests cover:

"""

import pytest
from sqlalchemy.orm import Session

from app.database import engine
from app.models import User, RoleEnum
from api.auth import hash_password

@pytest.fixture(scope="function")
def db_session():
    """Create a database session for testing."""
    session = Session(bind=engine)
    # Clean up test users before each test
    session.query(User).filter(User.email.like('%@test.auth.com')).delete()
    session.commit()
    yield session
    # Clean up after test
    session.query(User).filter(User.email.like('%@test.auth.com')).delete()
    session.commit()
    session.close()


class TestUserRoleIntegration:

    def test_success_change_role(self, client, db_session, admin_auth_header):

        user = User(
            email = "new_student@test.auth.com",
            password_hash = hash_password("password123"),
            full_name = "Test Student"
        )

        db_session.add(user)
        db_session.commit()

        assert user is not None
        assert user.role == RoleEnum.viewer

        response = client.patch(
            f"/api/users/{user.id}/role",
            json = {"role" : "lecturer"},
            headers = admin_auth_header
        )

        assert response.status_code == 200

        db_session.refresh(user)
        assert user.role == RoleEnum.lecturer


    def test_change_role_without_token(self, client, db_session):

        user = User(
                    email = "new_student@test.auth.com",
                    password_hash = hash_password("password123"),
                    full_name = "Test Student"
                )
        
        db_session.add(user)
        db_session.commit()
    
        assert user is not None
        assert user.role == RoleEnum.viewer

        response = client.patch(
               f"/api/users/{user.id}/role",
               json = {"role" : "lecturer"}
           )

        assert response.status_code == 401
        assert 'Authentication required' in response.json.get('error', '')


    def test_viewer_cannot_change_role(self, client, db_session, auth_headers):

        user = User(
            email = "new_student@test.auth.com",
            password_hash = hash_password("password123"),
            full_name = "Test Student"
        )
        
        db_session.add(user)
        db_session.commit()

        response = client.patch(
            f"/api/users/{user.id}/role",
            json = {"role" : "lecturer"},
            headers = auth_headers
        )

        assert response.status_code == 403
        db_session.refresh(user)
        assert user.role == RoleEnum.viewer


    def test_change_role_user_not_found(self, client, db_session, admin_auth_header):

        response = client.patch(
            f"/api/users/99999/role",
            json = {"role" : "lecturer"},
            headers = admin_auth_header
        )
        assert response.status_code == 404
        assert 'User not found' in response.json.get('error', '')

    def test_change_role_invalid_role(self, client, db_session, admin_auth_header):
        user = User(
            email = "new_student@test.auth.com",
            password_hash = hash_password("password123"),
            full_name = "Test Student"
        )

        db_session.add(user)
        db_session.commit()

        assert user is not None
        assert user.role == RoleEnum.viewer

        response = client.patch(
            f"/api/users/{user.id}/role",
            json = {"role" : "superadmin"},
            headers = admin_auth_header
        )

        assert response.status_code == 400
        assert "Invalid role" in response.json.get('error', '')