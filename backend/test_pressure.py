from app.services.pressure_detector import detect_pressure

message = """
Your bank account will be blocked today.
Send money immediately.
Don't tell anyone.
"""

result = detect_pressure(message)

print(result)