
import re
from typing import Any


PRESSURE_PATTERNS = {
    "urgency": {
        "weight": 15,
        "reason": "The sender is pressuring you to act without taking time to verify.",
        "patterns": [
            r"\bact immediately\b",
            r"\bimmediately\b",
            r"\burgent\b",
            r"\bwithin \d+ minutes?\b",
            r"\btoday only\b",
            r"\blast warning\b",
            r"\bdo it now\b",
            r"तुरंत करो",
            r"अभी करो",
            r"तुरंत जवाब दें",
            r"ಈಗಲೇ ಮಾಡಿ",
            r"ತಕ್ಷಣ ಮಾಡಿ",
            r"உடனே செய்யுங்கள்",
            r"இப்போதே செய்யுங்கள்",
            r"వెంటనే చేయండి",
            r"ఇప్పుడే చేయండి"
        ]
    },

    "fear_and_threats": {
        "weight": 20,
        "reason": "The sender is using fear or threats to influence your decision.",
        "patterns": [
            r"\baccount will be blocked\b",
            r"\baccount suspended\b",
            r"\blegal action\b",
            r"\bpolice action\b",
            r"\byou will be arrested\b",
            r"\baccount deactivated\b",
            r"\bpay the penalty\b",
            r"खाता बंद कर दिया जाएगा",
            r"खाता ब्लॉक हो जाएगा",
            r"कानूनी कार्रवाई",
            r"ಅಕೌಂಟ್ ಬ್ಲಾಕ್ ಆಗುತ್ತದೆ",
            r"ಖಾತೆ ಸ್ಥಗಿತಗೊಳ್ಳುತ್ತದೆ",
            r"சட்ட நடவடிக்கை",
            r"கணக்கு முடக்கப்படும்",
            r"ఖాతా బ్లాక్ అవుతుంది",
            r"చట్టపరమైన చర్య"
        ]
    },

    "authority_impersonation": {
        "weight": 20,
        "reason": "The sender may be pretending to represent an authority or trusted organization.",
        "patterns": [
            r"\bi am from your bank\b",
            r"\bbank official\b",
            r"\bpolice officer\b",
            r"\bgovernment officer\b",
            r"\bfrom the income tax department\b",
            r"\bi am your manager\b",
            r"मैं बैंक से बोल रहा हूँ",
            r"मैं पुलिस अधिकारी हूँ",
            r"ನಾನು ಬ್ಯಾಂಕ್‌ನಿಂದ ಮಾತನಾಡುತ್ತಿದ್ದೇನೆ",
            r"நான் வங்கியிலிருந்து பேசுகிறேன்",
            r"నేను బ్యాంక్ నుండి మాట్లాడుతున్నాను"
        ]
    },

    "secrecy_and_isolation": {
        "weight": 15,
        "reason": "The sender discourages you from checking the request with someone you trust.",
        "patterns": [
            r"\bdon't tell anyone\b",
            r"\bdo not tell anyone\b",
            r"\bkeep this secret\b",
            r"\bdon't inform your family\b",
            r"\bdo not contact anyone\b",
            r"किसी को मत बताना",
            r"इसे गुप्त रखें",
            r"ಯಾರಿಗೂ ಹೇಳಬೇಡಿ",
            r"ಇದನ್ನು ರಹಸ್ಯವಾಗಿಡಿ",
            r"யாரிடமும் சொல்லாதீர்கள்",
            r"ரகசியமாக வைத்திருங்கள்",
            r"ఎవరికీ చెప్పకండి",
            r"రహస్యంగా ఉంచండి"
        ]
    },

    "emotional_manipulation": {
        "weight": 15,
        "reason": "The message may be using emotional pressure to make you act quickly.",
        "patterns": [
            r"\bplease help me urgently\b",
            r"\bi am in trouble\b",
            r"\bonly you can help me\b",
            r"\bthis is an emergency\b",
            r"\btrust me without question\b",
            r"मुझे तुरंत पैसे भेजो",
            r"मैं मुसीबत में हूँ",
            r"ನಾನು ತೊಂದರೆಯಲ್ಲಿದ್ದೇನೆ",
            r"ನನಗೆ ತಕ್ಷಣ ಸಹಾಯ ಬೇಕು",
            r"நான் ஆபத்தில் இருக்கிறேன்",
            r"எனக்கு உடனே உதவி தேவை",
            r"నేను ఇబ్బందిలో ఉన్నాను",
            r"నాకు వెంటనే సహాయం కావాలి"
        ]
    },

    "payment_pressure": {
        "weight": 20,
        "reason": "The sender is pressuring you to make a payment.",
        "patterns": [
            r"\bpay now\b",
            r"\btransfer immediately\b",
            r"\bsend money now\b",
            r"\bpay registration fee\b",
            r"\bpay processing fee\b",
            r"\bdeposit immediately\b",
            r"अभी पैसे भेजो",
            r"तुरंत भुगतान करें",
            r"ಈಗಲೇ ಹಣ ಕಳುಹಿಸಿ",
            r"ತಕ್ಷಣ ಹಣ ಪಾವತಿಸಿ",
            r"உடனே பணம் அனுப்புங்கள்",
            r"உடனடியாக பணம் செலுத்துங்கள்",
            r"వెంటనే డబ్బు పంపండి",
            r"తక్షణమే చెల్లించండి"
        ]
    }
}


def detect_pressure(message: str) -> dict[str, Any]:
    """
    Detect psychological pressure and manipulation indicators.

    This function identifies text patterns.
    It does not prove that a sender is fraudulent.
    """

    if not isinstance(message, str):
        raise TypeError("Message must be a string.")

    detected = []
    evidence = []
    total_weight = 0

    normalized_message = re.sub(
        r"\s+",
        " ",
        message.casefold()
    )

    for category, details in PRESSURE_PATTERNS.items():

        matched_pattern = None

        for pattern in details["patterns"]:
            match = re.search(pattern, normalized_message)

            if match:
                matched_pattern = match.group(0)
                break

        if matched_pattern:

            detected.append(category)
            total_weight += details["weight"]

            evidence.append({
                "category": category,
                "matched_text": matched_pattern,
                "reason": details["reason"],
                "weight": details["weight"]
            })

    return {
        "pressure_score": min(total_weight, 100),
        "detected_pressure_tactics": detected,
        "evidence": evidence,
        "has_pressure_indicators": bool(detected)
    }
