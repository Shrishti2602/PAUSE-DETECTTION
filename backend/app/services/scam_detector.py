
import re
from urllib.parse import urlparse


TACTICS = {
    "urgency": {
        "patterns": [
            r"act immediately",
            r"urgent",
            r"within \d+ minutes",
            r"today only",
            r"immediately",
            r"last warning",
            r"expires today"
        ],
        "reason": "Creates artificial time pressure."
    },
    "fear": {
        "patterns": [
            r"account will be blocked",
            r"account suspended",
            r"legal action",
            r"police action",
            r"penalty",
            r"arrest",
            r"account deactivated"
        ],
        "reason": "Uses fear or threats to influence decisions."
    },
    "financial_manipulation": {
        "patterns": [
            r"transfer money",
            r"send money",
            r"processing fee",
            r"pay now",
            r"deposit",
            r"registration fee",
            r"upi payment"
        ],
        "reason": "Contains a financial request or payment pressure."
    },
    "credential_theft": {
        "patterns": [
            r"share your otp",
            r"enter otp",
            r"share your pin",
            r"password",
            r"bank details",
            r"verify your kyc",
            r"card details"
        ],
        "reason": "Requests sensitive credentials or financial information."
    },
    "secrecy": {
        "patterns": [
            r"don't tell anyone",
            r"keep this secret",
            r"do not inform anyone",
            r"confidential"
        ],
        "reason": "Attempts to prevent independent verification."
    },
    "reward_fraud": {
        "patterns": [
            r"you have won",
            r"claim your prize",
            r"lottery winner",
            r"guaranteed returns",
            r"free reward"
        ],
        "reason": "Uses an unexpected reward or financial promise."
    }
}


def analyze_message(message: str):

    text = message.lower()

    detected_tactics = []
    evidence = []
    score = 0

    weights = {
        "urgency": 15,
        "fear": 20,
        "financial_manipulation": 20,
        "credential_theft": 25,
        "secrecy": 15,
        "reward_fraud": 15
    }

    for tactic, details in TACTICS.items():

        for pattern in details["patterns"]:

            match = re.search(pattern, text)

            if match:

                detected_tactics.append(tactic)

                evidence.append({
                    "indicator": tactic.replace("_", " ").title(),
                    "matched_text": match.group(0),
                    "reason": details["reason"]
                })

                score += weights[tactic]
                break

    urls = re.findall(r"https?://\S+|www\.\S+", text)

    for url in urls:
        parsed = urlparse(
            url if url.startswith("http") else "https://" + url
        )

        domain = parsed.netloc.lower()

        score += 10

        evidence.append({
            "indicator": "Link detected",
            "matched_text": url,
            "reason": "A link was found. Its destination needs independent verification."
        })

        if any(short in domain for short in [
            "bit.ly", "tinyurl.com", "t.co"
        ]):
            score += 10
            detected_tactics.append("shortened_url")

    score = min(score, 100)

    if score >= 60:
        level = "HIGH"
    elif score >= 30:
        level = "MEDIUM"
    else:
        level = "LOW"

    recommendations = []

    if "credential_theft" in detected_tactics:
        recommendations.append(
            "Never share your OTP, PIN or password."
        )

    if "financial_manipulation" in detected_tactics:
        recommendations.append(
            "Do not transfer money before independently verifying the request."
        )

    if "urgency" in detected_tactics or "fear" in detected_tactics:
        recommendations.append(
            "Pause and verify the claim through an official channel."
        )

    if urls:
        recommendations.append(
            "Do not open the link until its destination is independently verified."
        )

    if not recommendations:
        recommendations.append(
            "Check the sender's identity and verify unusual requests independently."
        )

    return {
        "risk_score": score,
        "risk_level": level,
        "detected_tactics": list(set(detected_tactics)),
        "evidence": evidence,
        "recommendations": recommendations
    }
