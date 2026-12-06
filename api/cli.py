import click
from flask import Flask
from marshmallow import ValidationError

from app.database import SessionLocal
from app.models import User, RoleEnum
from api.auth import hash_password
from api.validations.validators import validate_email, validate_name


@click.command("create-admin")
def create_admin():
    db = SessionLocal()

    try:
        email = click.prompt("Email").strip().lower()
        full_name = click.prompt("Full name").strip()
        password = click.prompt("Password" , hide_input=True, confirmation_prompt=True)

        exitsting_user = db.query(User).filter(User.email == email).first()
        if exitsting_user:
            raise click.ClickException("Email already registered")
        
        try:
            validate_name(full_name)
            validate_email(email)
        except ValidationError as e:
            raise click.ClickException(str(e)) from e
        
        admin = User(
            email = email,
            full_name = full_name,
            password_hash = hash_password(password),
            role = RoleEnum.admin
        )

        db.add(admin)
        db.commit()

        click.echo("Administrator created successful")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

def register_commands(app:Flask):
    app.cli.add_command(create_admin)