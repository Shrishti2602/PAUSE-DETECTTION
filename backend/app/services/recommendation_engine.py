
from typing import Any

from app.services.scam_detector import analyze_message
from app.services.pressure_detector import detect_pressure
from app.services.action_engine import get_action_plan


TACTIC_EXPLANATIONS = {
    "urgency": "The sender is trying to make you act quickly without checking.",
    "fear": "The message uses threats or frightening claims.",
    "fear_and_threats": "The message uses threats or frightening claims.",
    "credential_theft": "Someone may be trying to obtain your private account information.",
    "financial_manipulation": "The message contains a financial request or payment pressure.",
    "payment_pressure": "The sender is pressuring you to make a payment.",
    "secrecy": "The sender discourages you from checking with others.",
    "secrecy_and_isolation": "The sender discourages independent verification.",
    "reward_fraud": "The message promises an unexpected reward.",
    "authority_impersonation": "The sender may be pretending to represent a trusted authority.",
    "emotional_manipulation": "The message may be using emotions to influence your decision.",
    "remote_access": "The sender requests access to your device.",
    "malicious_app": "The message asks you to install an unfamiliar application.",
    "shortened_url": "The message contains a shortened web address."
}


def generate_summary(tactics: list[str]) -> str:

    if not tactics:
        return (
            "We did not identify any of the scam patterns currently "
            "supported by PAUSE. This does not prove the message is safe."
        )

    if "credential_theft" in tactics:
        return (
            "This message contains a request for sensitive account "
            "information. Never share your OTP, PIN or password."
        )

    if "authority_impersonation" in tactics:
        return (
            "The sender may be pretending to represent a trusted "
            "organization. Verify their identity independently."
        )

    if "financial_manipulation" in tactics or "payment_pressure" in tactics:
        return (
            "This message contains payment-related pressure. "
            "Do not transfer money before independently verifying the request."
        )

    return (
        "This message contains suspicious communication patterns. "
        "Pause and verify the sender before taking action."
    )


def generate_recommendations(tactics: list[str], urls: list[str]) -> list[str]:

    recommendations = []

    if "credential_theft" in tactics:
        recommendations.append(
            "Never share an OTP, UPI PIN or password with anyone."
        )

    if "urgency" in tactics or "fear" in tactics or "fear_and_threats" in tactics:
        recommendations.append(
            "Do not let threats or deadlines pressure you into acting."
        )

    if "financial_manipulation" in tactics or "payment_pressure" in tactics:
        recommendations.append(
            "Verify payment requests using an independently obtained contact."
        )

    if "authority_impersonation" in tactics:
        recommendations.append(
            "Contact the claimed organization using its official website or app."
        )

    if "secrecy" in tactics or "secrecy_and_isolation" in tactics:
        recommendations.append(
            "Speak to someone you trust before making an important decision."
        )

    if "remote_access" in tactics:
        recommendations.append(
            "Do not enable remote access for an unverified person."
        )

    if "malicious_app" in tactics:
        recommendations.append(
            "Do not install unfamiliar APK files or applications from message links."
        )

    if urls:
        recommendations.append(
            "Do not open the detected link until its destination is independently verified."
        )

    if not recommendations:
        recommendations.append(
            "Check the sender's identity and verify unusual requests independently."
        )

    return recommendations


def analyze_and_recommend(
    message: str,
    situation: str = "received_message"
) -> dict[str, Any]:
    """
    Combine message detection, pressure detection and
    situation-specific safety guidance.

    Risk score is an indicator score, not a probability
    that a message is fraudulent.
    """

    if not isinstance(message, str):
        raise TypeError("Message must be a string.")

    message = message.strip()

    if len(message) < 3:
        raise ValueError("Please enter a message containing at least 3 characters.")

    if len(message) > 10000:
        raise ValueError("Message cannot exceed 10,000 characters.")

    scam_result = analyze_message(message)
    pressure_result = detect_pressure(message)

    scam_tactics = scam_result.get("detected_tactics", [])
    pressure_tactics = pressure_result.get(
        "detected_pressure_tactics", []
    )

    # Combine indicators without counting the same tactic twice.
    combined_tactics = list(dict.fromkeys(
        scam_tactics + pressure_tactics
    ))

    # Use the strongest indicator score rather than blindly
    # adding scores from overlapping detectors.
    risk_score = max(
        scam_result.get("risk_score", 0),
        pressure_result.get("pressure_score", 0)
    )

    if risk_score >= 60:
        risk_level = "HIGH"
    elif risk_score >= 30:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    evidence = (
        scam_result.get("evidence", [])
        + pressure_result.get("evidence", [])
    )

    explanations = []

    for tactic in combined_tactics:
        explanations.append({
            "tactic": tactic,
            "explanation": TACTIC_EXPLANATIONS.get(
                tactic,
                "A potentially suspicious communication pattern was identified."
            )
        })

    url_count = scam_result.get("url_count", 0)

    urls_detected = url_count > 0

    action_plan = get_action_plan(situation)

    return {
        "success": True,

        "risk": {
            "score": risk_score,
            "level": risk_level,
            "score_type": "heuristic_indicator_score",
            "disclaimer": (
                "This score is not a probability of fraud. "
                "A low score does not guarantee safety."
            )
        },

        "explanation": {
            "summary": generate_summary(combined_tactics),
            "detected_tactics": combined_tactics,
            "details": explanations
        },

        "evidence": evidence,

        "link_inspection": {
            "links_detected": urls_detected,
            "link_count": url_count,
            "reputation_status": "not_checked",
            "message": (
                "Link reputation has not been externally verified."
                if urls_detected else
                "No web links were detected in the message."
            )
        },

        "recommendations": generate_recommendations(
            combined_tactics,
            ["detected"] if urls_detected else []
        ),

        "action_plan": action_plan
    }
