import argparse
from getpass import getpass

from app.core.admin_bootstrap import create_first_admin
from app.core.database import SessionLocal


def create_admin_command() -> None:
    name = input("Administrator name: ").strip()
    email = input("Administrator email: ").strip()
    password = getpass("Administrator password (12+ characters): ")
    confirmation = getpass("Confirm password: ")
    if password != confirmation:
        raise SystemExit("Passwords do not match")

    with SessionLocal() as session:
        try:
            admin = create_first_admin(
                session,
                name=name,
                email=email,
                password=password,
            )
        except ValueError as exc:
            raise SystemExit(str(exc)) from exc
    print(f"Initial administrator created for {admin.email}.")


def main() -> None:
    parser = argparse.ArgumentParser(description="EventFlow administrative commands")
    parser.add_argument("command", choices=["create-admin"])
    args = parser.parse_args()
    if args.command == "create-admin":
        create_admin_command()


if __name__ == "__main__":
    main()
