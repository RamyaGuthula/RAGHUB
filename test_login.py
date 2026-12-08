from getpass import getpass
from auth import login_user

email = input("Enter email: ")
password = getpass("Enter password: ")

user, message = login_user(email, password)

print(message)

if user:
    print("Welcome:", user["FullName"])
    print("Role:", user["RoleName"])
    