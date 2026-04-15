import typer
from app.database import create_db_and_tables, get_session, drop_all
from app.models import User
from sqlmodel import select, or_
from sqlalchemy.exc import IntegrityError

cli = typer.Typer()

@cli.command()
def initialize():
    """Drop all tables, recreate them, and seed the database with a default user."""
    with get_session() as db:
        drop_all()
        create_db_and_tables()
        bob = User('bob', 'bob@mail.com', 'bobpass')
        db.add(bob)
        db.commit()
        db.refresh(bob)
        print("Database Initialized")

@cli.command()
def get_user(username: str = typer.Argument(..., help="The username of the user to retrieve.")):
    """Find and display a user by their exact username."""
    with get_session() as db:
        user = db.exec(select(User).where(User.username == username)).first()
        if not user:
            print(f'{username} not found!')
            return
        print(user)

@cli.command()
def get_all_users():
    """List all users in the database."""
    with get_session() as db:
        all_users = db.exec(select(User)).all()
        if not all_users:
            print("No users found")
        else:
            for user in all_users:
                print(user)

@cli.command()
def change_email(
    username: str = typer.Argument(..., help="The username of the user whose email will be updated."),
    new_email: str = typer.Argument(..., help="The new email address to assign to the user.")
):
    """Update the email address of an existing user."""
    with get_session() as db:
        user = db.exec(select(User).where(User.username == username)).first()
        if not user:
            print(f'{username} not found! Unable to update email.')
            return
        user.email = new_email
        db.add(user)
        db.commit()
        print(f"Updated {user.username}'s email to {user.email}")

@cli.command()
def create_user(
    username: str = typer.Argument(..., help="A unique username for the new user."),
    email: str = typer.Argument(..., help="A unique email address for the new user."),
    password: str = typer.Argument(..., help="The password for the new user.")
):
    """Create a new user with the given username, email, and password."""
    with get_session() as db:
        newuser = User(username, email, password)
        try:
            db.add(newuser)
            db.commit()
        except IntegrityError as e:
            db.rollback()
            print("Username or email already taken!")
        else:
            print(newuser)

@cli.command()
def delete_user(username: str = typer.Argument(..., help="The username of the user to delete.")):
    """Delete a user from the database by username."""
    with get_session() as db:
        user = db.exec(select(User).where(User.username == username)).first()
        if not user:
            print(f'{username} not found! Unable to delete user.')
            return
        db.delete(user)
        db.commit()
        print(f'{username} deleted')

@cli.command()
def search_users(query: str = typer.Argument(..., help="Partial text to match against username or email.")):
    """Search for users whose username or email contains the given query string."""
    with get_session() as db:
        results = db.exec(
            select(User).where(
                or_(User.username.contains(query), User.email.contains(query))
            )
        ).all()
        if not results:
            print(f'No users found matching "{query}"')
        else:
            for user in results:
                print(user)

@cli.command()
def list_users(
    limit: int = typer.Argument(10, help="Maximum number of users to return."),
    offset: int = typer.Argument(0, help="Number of users to skip before returning results.")
):
    """List users with pagination. Returns up to LIMIT users starting from OFFSET."""
    with get_session() as db:
        users = db.exec(select(User).offset(offset).limit(limit)).all()
        if not users:
            print("No users found")
        else:
            for user in users:
                print(user)

if __name__ == "__main__":
    cli()