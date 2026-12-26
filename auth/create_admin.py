from getpass import getpass

from auth.user_manager import create_user, get_user_by_username


def main():
    print("\nCREATE ADMIN ACCOUNT")
    print("=" * 35)

    username = input("Admin username: ").strip()
    email = input("Admin email: ").strip()

    password = getpass("Admin password: ")
    confirm_password = getpass("Confirm password: ")

    if password != confirm_password:
        print("Error: Passwords do not match.")
        return

    try:
        create_user(
            username=username,
            email=email,
            password=password,
            role="ADMIN"
        )

        print("\nAdmin account created successfully!")
        print("Username:", username)
        print("Role: ADMIN")

    except ValueError as error:
        print("Error:", error)

    except Exception as error:
        print("Account creation failed:", error)


if __name__ == "__main__":
    main()
