from getpass import getpass
from auth.user_manager import create_user

print("CREATE REVIEWER ACCOUNT")
print("=======================")

username = input("Enter reviewer username: ")
email = input("Enter reviewer email: ")
password = getpass("Enter reviewer password: ")

try:
    create_user(username, email, password, role="REVIEWER")
    print("\nReviewer account created successfully!")
except Exception as error:
    print("\nAccount creation failed:", error)
