
print("AI LEAD QUALIFICATION AGENT")
print("=" * 35)

# Collect customer information

name = input("Enter your name: ")
email = input("Enter your email: ")
business = input("Enter your business name: ")
while True:
    try:
        budget = float(input("What is your monthly budget in USD? "))

        if budget <= 0:
            print("Budget must be greater than zero.")
        else:
            break

    except ValueError:
        print("Please enter a valid number.")
requirement = input("What service do you need? ")

print("\nCUSTOMER INFORMATION")
print("=" * 35)

print("Name:", name)
print("Email:", email)
print("Business:", business)
print("Budget: $", budget)
print("Requirement:", requirement)
