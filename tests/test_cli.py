from app.database import SessionLocal
from app.models import User, RoleEnum
from api.auth import verify_password

class TestCreateAdmin:

    def test_create_admin_success(self, app):
        runner = app.test_cli_runner()

        result = runner.invoke(
            args=["create-admin"],
            input="admin@cli.test.com\nTest Admin\npassword123\npassword123\n"
        )

        assert result.exit_code == 0
        assert "Administrator created successful" in result.output

        db = SessionLocal()
        try:
            user = db.query(User).filter_by(email="admin@cli.test.com").first()

            assert user is not None
            assert user.role == RoleEnum.admin
            assert verify_password("password123" , user.password_hash)
        finally:
            db.close()

    def test_crete_admin_duplicate_email(self, app):
        runner = app.test_cli_runner()

        input_data = ("duplicate@cli.test.com\nTest Admin\npassword123\npassword123\n")

        first_result = runner.invoke(args=["create-admin"], input=input_data)
        assert first_result.exit_code == 0

        second_result = runner.invoke(args=["create-admin"], input=input_data)
        assert second_result.exit_code == 1
        assert "Email already registered" in second_result.output

    