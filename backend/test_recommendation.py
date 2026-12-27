from app.services.recommendation_engine import analyze_and_recommend

message = """
Your bank account will be blocked today.
Share your OTP immediately.
Don't tell anyone.
"""

result = analyze_and_recommend(
    message=message,
    situation="received_message"
)

print("\nPAUSE ANALYSIS")
print("=" * 40)

print("Risk:", result["risk"])
print("\nExplanation:", result["explanation"]["summary"])

print("\nDetected tactics:")

for tactic in result["explanation"]["detected_tactics"]:
    print("-", tactic)

print("\nRecommendations:")

for item in result["recommendations"]:
    print("-", item)

print("\nAction plan:", result["action_plan"]["title"])