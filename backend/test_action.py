from app.services.action_engine import (
    get_action_plan,
    get_available_situations
)

print("AVAILABLE SITUATIONS:")
print(get_available_situations())

print("\nTEST: OTP SHARED")

result = get_action_plan("shared_otp")

print("Title:", result["title"])
print("Severity:", result["severity"])

print("\nRECOVERY STEPS:")

for index, step in enumerate(result["steps"], start=1):
    print(f"{index}. {step}")