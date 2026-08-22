import re
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger("cybershield.scam_detector")

SOCIAL_ENGINEERING_PATTERNS = {
    "urgency": {
        "keywords": ["urgent", "immediately", "right now", "instantly", "asap", "within 10 minutes", "within minutes",
                     "time sensitive", "expire today", "last chance", "hurry", "don't wait", "act now",
                     "limited time", "today only", "within 24 hours", "within 12 hours", "within 1 hour",
                     "விரைவாக", "உடனடியாக", " உடனே"],
        "patterns": [r"within \d+ minutes?", r"within \d+ hours?", r"expires?\s+(in\s+)?\d+"],
        "weight": 20,
        "description": "Creates artificial time pressure to prevent rational thinking"
    },
    "fear": {
        "keywords": ["fear", "threaten", "arrested", "jail", "police", "legal action", "criminal", "investigation",
                     "warrant", "court", "non-bailable", "police complaint", "crime branch", "cyber cell",
                     "arrest warrant", "custody", "prosecution", "வடக்கiewicz", "வெறுப்பு", "காவல்த்",
                     "தடைசார்", "பolite"],
        "patterns": [r"(will be|get)\s+(arrested|blocked|cancelled|terminated)", r"(arrest|criminal)\s+(warrant|case)"],
        "weight": 20,
        "description": "Instills fear to manipulate victim into compliance"
    },
    "authority": {
        "keywords": ["government", "officer", "official", "court", "judge", "magistrate", "investigation",
                     "cyber cell", "police station", "headquarters", "central bureau", "cbi", "fbi",
                     "bank manager", "branch manager", "customer care", "executive", "team", "department",
                     "from the desk", "this is", "calling from", "representative", "agent", "officer"],
        "patterns": [r"(this is|speaking from)\s+(the\s+)?(police|bank|cbi|court|government)", r"(mr|mrs|ms)\s+\w+\s+(here|speaking)"],
        "weight": 15,
        "description": "Impersonates authority figures to gain trust and compliance"
    },
    "secrecy": {
        "keywords": ["secret", "confidential", "don't tell", "don't share", "between us", "no one else",
                     "keep it confidential", "private", "personal matter", "don't inform", "do not discuss",
                     "do not tell anyone", "don't talk to anyone", "family should not know",
                     "தவிர்க்க", "மறைவு", "யாருக்கும் சொல்லாதே"],
        "patterns": [r"don'?t\s+(tell|share|inform|discuss)", r"(keep|this is)\s+(confidential|secret|private)"],
        "weight": 15,
        "description": "Prevents victim from seeking advice or verification"
    },
    "otp_harvest": {
        "keywords": ["otp", "one time password", "one-time password", "verification code", "verify code",
                     "transaction password", "mpin", "upi pin", "bank pin", "debit card pin",
                     "security code", "passcode", "validation code", "OTP", "OTP குறியீடு"],
        "patterns": [r"\b(otp|one.?time.?password|verification.?code|mpin|upi.?pin)\b", r"share.*?(otp|code|pin)"],
        "weight": 25,
        "description": "Attempts to steal one-time passwords or verification codes"
    },
    "password_harvest": {
        "keywords": ["password", "pin", "passcode", "login", "credentials", "username", "user id",
                     "account number", "cvv", "expiry date", "debit card number", "credit card number"],
        "patterns": [r"(enter|share|give)\s+(your\s+)?(password|pin|credentials)", r"login\s+(details|credentials|information)"],
        "weight": 25,
        "description": "Attempts to steal login credentials or personal information"
    },
    "payment_request": {
        "keywords": ["pay", "payment", "transfer", "send money", "deposit", "refund", "fee", "charge",
                     "registration fee", "processing fee", "verification fee", "security deposit",
                     "advance payment", "partial payment", "amount", "rupees", "rs.", "inr",
                     "பணம்", "பண.transfer", "ரூபாய்"],
        "patterns": [r"(pay|transfer|send)\s+(rs\.?|inr|rupees)?\s*\d+", r"(registration|processing|verification)\s+fee"],
        "weight": 20,
        "description": "Requests payment under false pretenses"
    },
    "reward_bait": {
        "keywords": ["prize", "won", "winner", "lottery", "lucky draw", "reward", "bonus", "cashback",
                     "congratulations", "selected", "you have won", "free", "gift", "offer", "deal",
                     "unclaimed", "claim now", "reward points", "cash prize", "விருது", "பரிசு"],
        "patterns": [r"you\s+(have\s+)?won", r"congratulations.*?(you|selected|winner)"],
        "weight": 15,
        "description": "Uses false rewards to entice victims"
    },
    "account_suspension": {
        "keywords": ["blocked", "suspended", "closed", "terminated", "deactivated", "cancelled",
                     "expired", "frozen", "restricted", "limited", "hold", "locked", "disabled"],
        "patterns": [r"(account|card|bank)\s+(will be|has been|is)\s+(blocked|suspended|closed|cancelled|terminated)"],
        "weight": 15,
        "description": "Threatens account closure to pressure victim into action"
    },
    "legal_threat": {
        "keywords": ["court", "case", "fir", "complaint", "legal notice", "summons", "warrant",
                     "non-bailable", "judicial", "prosecution", "attorney", "lawyer", "advocate",
                     "legal action", "criminal case", "investigation", "arrest warrant", "police case"],
        "patterns": [r"(fir|legal notice|court case|criminal case)", r"(non.?bailable)\s+(warrant|offence|offense)"],
        "weight": 20,
        "description": "Threatens legal consequences to coerce victim"
    },
    "emotional_manipulation": {
        "keywords": ["help", "save", "emergency", "critical", "urgent help", "life", "death",
                     "family", "daughter", "son", "wife", "husband", "accident", "hospital",
                     "medical", "blood", "rescue", "urgent help", "நண்பர்", "உதவி"],
        "patterns": [r"(help|save)\s+(me|him|her|them|my\s+\w+)", r"(urgent|emergency)\s+(help|matter|situation)"],
        "weight": 15,
        "description": "Exploits emotions to bypass rational judgment"
    }
}

SCAM_CATEGORIES = {
    "otp_fraud": {
        "keywords": ["otp", "one time password", "verification code", "mpin", "upi pin"],
        "weight": 1.0
    },
    "bank_impersonation": {
        "keywords": ["bank", "account", "branch", "manager", "ifsc", "account number"],
        "weight": 0.9
    },
    "upi_fraud": {
        "keywords": ["upi", "phonepe", "gpay", "paytm", "google pay", "bhim", "collect request"],
        "weight": 0.9
    },
    "phishing": {
        "keywords": ["link", "click", "website", "login", "update account", "verify account", "http", "https"],
        "weight": 0.85
    },
    "digital_arrest_scam": {
        "keywords": ["arrest", "warrant", "police", "cyber cell", "cbi", "crime branch", "legal action"],
        "weight": 1.0
    },
    "fake_police_scam": {
        "keywords": ["police", "inspector", "thana", "station", "officer", "investigation"],
        "weight": 0.95
    },
    "kyc_scam": {
        "keywords": ["kyc", "aadhaar", "pan", "verification", "document", "identity"],
        "weight": 0.9
    },
    "job_scam": {
        "keywords": ["job", "work from home", "data entry", "registration fee", "joining fee", "offer letter"],
        "weight": 0.85
    },
    "investment_scam": {
        "keywords": ["invest", "trading", "stock", "crypto", "bitcoin", "returns", "profit", "multiply"],
        "weight": 0.9
    },
    "loan_scam": {
        "keywords": ["loan", "credit", "emi", "interest", "pre-approved", "instant loan"],
        "weight": 0.85
    },
    "courier_scam": {
        "keywords": ["courier", "parcel", "delivery", "customs", "seized", "address"],
        "weight": 0.8
    },
    "fake_customer_support": {
        "keywords": ["customer care", "support", "executive", "representative", "caller"],
        "weight": 0.8
    },
    "prize_scam": {
        "keywords": ["prize", "won", "lottery", "lucky draw", "reward", "congratulations"],
        "weight": 0.85
    },
    "identity_theft": {
        "keywords": ["aadhaar", "pan card", "passport", "identity", "credentials", "personal details"],
        "weight": 0.9
    },
    "credential_harvesting": {
        "keywords": ["login", "password", "username", "credentials", "account details"],
        "weight": 0.9
    }
}

class ScamDetector:
    def __init__(self):
        self.social_patterns = SOCIAL_ENGINEERING_PATTERNS
        self.categories = SCAM_CATEGORIES
        try:
            from ml.classifier import ml_classifier
            ml_classifier.load()
            self.ml_classifier = ml_classifier
        except Exception as e:
            logger.warning(f"ML classifier not available: {e}")
            self.ml_classifier = None

    def _detect_social_engineering(self, text: str) -> Dict[str, Any]:
        text_lower = text.lower()
        detected = {}
        for indicator, config in self.social_patterns.items():
            score = 0
            matched_keywords = []
            for kw in config["keywords"]:
                if kw.lower() in text_lower:
                    score += 1
                    matched_keywords.append(kw)
            for pat in config.get("patterns", []):
                if re.search(pat, text_lower):
                    score += 2
                    if not any(k.lower() in text_lower for k in matched_keywords):
                        matched_keywords.append(pat)
            if score > 0:
                detected[indicator] = {
                    "score": min(score, 3),
                    "weight": config["weight"],
                    "description": config["description"],
                    "matched_keywords": matched_keywords[:5]
                }
        return detected

    def _classify_category(self, text: str, social_indicators: Dict) -> tuple:
        text_lower = text.lower()
        scores = {}
        for cat, config in self.categories.items():
            score = sum(1 for kw in config["keywords"] if kw.lower() in text_lower) * config["weight"]
            scores[cat] = score
        for indicator in social_indicators:
            if indicator == "otp_harvest":
                scores["otp_fraud"] = scores.get("otp_fraud", 0) + 2
                scores["bank_impersonation"] = scores.get("bank_impersonation", 0) + 1
            if indicator == "legal_threat":
                scores["digital_arrest_scam"] = scores.get("digital_arrest_scam", 0) + 2
                scores["fake_police_scam"] = scores.get("fake_police_scam", 0) + 1
            if indicator == "payment_request":
                scores["loan_scam"] = scores.get("loan_scam", 0) + 0.5
                scores["job_scam"] = scores.get("job_scam", 0) + 0.5
        if not scores or max(scores.values()) == 0:
            return "other_suspicious_activity", 30
        best = max(scores, key=scores.get)
        return best, min(95, 40 + int(scores[best] * 15))

    def _calculate_risk_score(self, social_indicators: Dict, category: str, text: str = "", safe_reduction: int = 0) -> tuple:
        base_score = 5
        for indicator, data in social_indicators.items():
            base_score += data["weight"]
        if self.ml_classifier and text:
            ml_result = self.ml_classifier.predict(text)
            if ml_result:
                if ml_result["prediction"] == "scam":
                    base_score += int(ml_result["confidence"] * 0.2)
                else:
                    base_score = max(5, base_score - 10)
        base_score = max(5, base_score - safe_reduction)
        base_score = min(100, base_score)
        if base_score >= 86:
            level = "CRITICAL"
        elif base_score >= 61:
            level = "HIGH"
        elif base_score >= 31:
            level = "MEDIUM"
        else:
            level = "LOW"
        confidence = max(60, min(98, base_score + 10))
        return base_score, level, confidence

    def _detect_safe_signals(self, text: str) -> Dict[str, Any]:
        text_lower = text.lower()
        safe = []
        score_reduction = 0
        patterns = [
            (r"ignore (this message|this (sms|text))? ?if you (did not|didn't) (request|initiate|raise|make|ask)", "Self-dispute clause ('ignore if you didn't request')", 25),
            (r"do not share (this|your).*(otp|password|pin|credentials|cvv)", "Advises not sharing OTP/password", 20),
            (r"this is an? (automated|auto|system|transactional) (message|alert|notification|sms)", "Identifies itself as automated/transactional", 15),
            (r"(txn|ref|reference|receipt|invoice|complaint id|tracking|policy|order|roll|application)[:\s#]+[a-z0-9]+", "Contains a structured reference number", 10),
            (r"(netbanking|official app|bank app|mutual fund|statement|demat|sip|emi|premium|insurance)", "Uses standard banking/financial terminology without a request", 5),
            (r"(no action (is )?required|no need to (reply|respond|act)|kindly ignore)", "States no action is required", 15),
        ]
        for pat, desc, reduction in patterns:
            if re.search(pat, text_lower):
                safe.append({"signal": desc, "reduction": reduction})
                score_reduction += reduction
        return {"signals": safe, "reduction": min(score_reduction, 45)}

    def _detect_language(self, text: str) -> str:
        tamil_chars = len(re.findall(r"[\u0B80-\u0BFF]", text))
        if tamil_chars > len(text) * 0.3:
            if re.search(r"[A-Za-z]", text):
                return "tanglish"
            return "tamil"
        return "english"

    def _get_safety_instructions(self, risk_level: str, indicators: Dict) -> List[str]:
        instructions = []
        if risk_level in ["HIGH", "CRITICAL"]:
            instructions.append("Do not share OTP or passwords")
            instructions.append("Do not transfer money or make payments")
            instructions.append("Do not click any links in the message")
            if "authority" in indicators:
                instructions.append("End the call/message and verify independently")
            if "legal_threat" in indicators:
                instructions.append("Contact the real police or cyber cell through official channels")
            instructions.append("Preserve screenshots as evidence")
            instructions.append("Report to the official cybercrime portal")
        elif risk_level == "MEDIUM":
            instructions.append("Be cautious and verify independently")
            instructions.append("Do not share sensitive information")
        else:
            instructions.append("Always verify before taking any action")
        return instructions

    def _get_next_actions(self, category: str, risk_level: str) -> List[str]:
        actions = []
        if risk_level in ["HIGH", "CRITICAL"]:
            actions.append("Block the contact number immediately")
            actions.append("Report the incident at https://cybercrime.gov.in")
            if category in ["otp_fraud", "bank_impersonation"]:
                actions.append("Contact your bank directly using the number on the back of your card")
            if category in ["digital_arrest_scam", "fake_police_scam"]:
                actions.append("Visit the nearest police station to verify")
            if category in ["upi_fraud"]:
                actions.append("Check your UPI app for unauthorized transactions")
        else:
            actions.append("Monitor your accounts for unusual activity")
        return actions

    def _get_cybercrime_reporting(self, category: str, input_type: str = "text", url: str = None) -> Dict[str, Any]:
        """Return cybercrime reporting contact details for India."""
        reporting = {
            "helpline": {
                "number": "1930",
                "name": "National Cyber Crime Helpline (24x7)",
                "description": "Toll-free number for reporting cyber crimes in India",
                "available": "24 hours, 7 days a week"
            },
            "portal": {
                "name": "National Cyber Crime Reporting Portal",
                "url": "https://cybercrime.gov.in",
                "description": "Official Government of India portal to report cyber crimes. File complaints for financial fraud, social media crimes, cyber harassment, and more."
            },
            "email_contacts": [
                {"email": "cybercell-ncr@delhipolice.gov.in", "name": "Delhi Police Cyber Cell", "region": "Delhi NCR"},
                {"email": "cybercell@mahapolice.gov.in", "name": "Mumbai Police Cyber Cell", "region": "Maharashtra"},
                {"email": "cybercrime@ksp.kar.nic.in", "name": "Karnataka Police Cyber Cell", "region": "Karnataka"},
                {"email": "cybercell@tnpolice.gov.in", "name": "Tamil Nadu Police Cyber Cell", "region": "Tamil Nadu"},
                {"email": "spscybercrime@tspolice.gov.in", "name": "Telangana Police Cyber Cell", "region": "Telangana"},
                {"email": "cybercell@wbpolice.gov.in", "name": "West Bengal Police Cyber Cell", "region": "West Bengal"}
            ],
            "reporting_websites": [
                {"url": "https://cybercrime.gov.in", "name": "National Cyber Crime Portal", "description": "Report all types of cyber crimes. Track your complaint status online."},
                {"url": "https://sanchar.saathi.gov.in", "name": "Sanchar Saathi (TRAI)", "description": "Report stolen/lost phones, suspicious calls and messages."},
                {"url": "https://www.incometax.gov.in", "name": "Income Tax Department", "description": "Report phishing emails impersonating Income Tax."},
                {"url": "https://www.rbi.org.in", "name": "RBI (Reserve Bank of India)", "description": "Report unauthorized banking transactions and phishing."},
                {"url": "https://www.npci.org.in", "name": "NPCI (UPI)", "description": "Report UPI-related frauds and unauthorized transactions."}
            ],
            "google_reporting": {
                "phishing_url": "https://safebrowsing.google.com/safebrowsing/report_phish/",
                "malware_url": "https://safebrowsing.google.com/safebrowsing/report_badware/",
                "description": "Report phishing pages and malware to Google Safe Browsing for protection of all users"
            }
        }
        if input_type == "url" and url:
            reporting["report_this_url"] = {
                "google_phishing": f"https://safebrowsing.google.com/safebrowsing/report_phish/?url={url}",
                "url_void": f"https://www.virustotal.com/gui/home/url",
                "check_url": f"https://transparencyreport.google.com/safe-browsing/search?url={url}"
            }
        return reporting

    def analyze_text(self, text: str, language: Optional[str] = None) -> Dict[str, Any]:
        logger.info(f"Analyzing text ({len(text)} chars)")
        if language is None:
            language = self._detect_language(text)
        social_indicators = self._detect_social_engineering(text)
        safe = self._detect_safe_signals(text)
        category, cat_confidence = self._classify_category(text, social_indicators)
        risk_score, risk_level, confidence = self._calculate_risk_score(social_indicators, category, text=text, safe_reduction=safe["reduction"])
        detected = [indicator.replace("_", " ").title() for indicator in social_indicators]
        verdict = "SCAM_DETECTED" if risk_level in ["HIGH", "CRITICAL"] else "SUSPICIOUS" if risk_level == "MEDIUM" else "LOW_RISK"
        if not social_indicators:
            verdict = "INSUFFICIENT_EVIDENCE"
            risk_score = 5
            risk_level = "LOW"
            confidence = 30
        risk_factors = []
        for indicator, data in sorted(social_indicators.items(), key=lambda x: -x[1]["weight"]):
            risk_factors.append({
                "factor": indicator.replace("_", " ").title(),
                "score_added": data["weight"],
                "description": data["description"],
                "evidence": data["matched_keywords"][:3]
            })
        result = {
            "verdict": verdict,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "confidence": confidence,
            "category": category,
            "language": language,
            "social_engineering": {
                indicator: {
                    "level": "HIGH" if data["score"] >= 3 else "MEDIUM" if data["score"] == 2 else "LOW",
                    "description": data["description"],
                    "evidence": data["matched_keywords"][:5]
                }
                for indicator, data in social_indicators.items()
            },
            "detected_indicators": detected,
            "risk_factors": risk_factors[:10],
            "safety_instructions": self._get_safety_instructions(risk_level, social_indicators),
            "next_actions": self._get_next_actions(category, risk_level),
            "disclaimer": "This is an AI-assisted analysis and should not be considered legal or financial advice. Always verify through official channels.",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "model_version": "2.0.0-rule-based+ml"
        }
        if risk_level in ["HIGH", "CRITICAL"]:
            result["cybercrime_reporting"] = self._get_cybercrime_reporting(category, "text")
        return result

    def analyze_url(self, url: str) -> Dict[str, Any]:
        logger.info(f"Analyzing URL: {url[:100]}")
        from urllib.parse import urlparse
        import re
        try:
            parsed = urlparse(url.strip())
        except Exception:
            return {"error": "Invalid URL format", "verdict": "ERROR", "risk_score": 0}
        if not parsed.netloc:
            # Handle cases where scheme is missing; re-parse with a dummy scheme
            try:
                parsed = urlparse("http://" + url.strip())
            except Exception:
                return {"error": "Invalid URL format", "verdict": "ERROR", "risk_score": 0}
        domain = parsed.netloc.lower()
        if "@" in domain:
            domain = domain.split("@")[-1]
        path = (parsed.path or "").lower()
        query = (parsed.query or "").lower()
        signals = []
        score = 0

        KNOWN_BRANDS = {
            "google": "google.com", "gmail": "google.com", "amazon": "amazon.com",
            "microsoft": "microsoft.com", "outlook": "microsoft.com", "live": "microsoft.com",
            "apple": "apple.com", "icloud": "apple.com", "facebook": "facebook.com",
            "meta": "facebook.com", "instagram": "instagram.com", "whatsapp": "whatsapp.com",
            "twitter": "twitter.com", "x": "twitter.com", "linkedin": "linkedin.com",
            "netflix": "netflix.com", "paypal": "paypal.com", "paytm": "paytm.com",
            "phonepe": "phonepe.com", "gpay": "google.com", "googlepay": "google.com",
            "flipkart": "flipkart.com", "sbi": "sbi.co.in", "sbionline": "sbi.co.in",
            "hdfc": "hdfcbank.com", "icici": "icicibank.com", "axis": "axisbank.com",
            "airtel": "airtel.in", "jio": "jio.com", "vodafone": "vodafone.in",
            "irctc": "irctc.co.in", "income tax": "incometax.gov.in", "epfo": "epfindia.gov.in",
            "aadhaar": "uidai.gov.in", "uidai": "uidai.gov.in", "digilocker": "digilocker.gov.in",
        }

        def normalize_domain(d):
            return d.lower().replace("0", "o").replace("1", "l").replace("3", "e").replace("5", "s").replace("7", "t").replace("$", "s")

        exact_safe = False
        for brand, legit in KNOWN_BRANDS.items():
            if domain == legit or domain.endswith("." + legit):
                exact_safe = True
                break

        if exact_safe:
            score = max(score, 5)
            signals.append({"signal": "Verified official domain", "weight": 0, "description": f"Domain '{domain}' matches a known legitimate brand domain"})
            return {
                "verdict": "LOW_RISK",
                "risk_score": 5,
                "risk_level": "LOW",
                "url": url,
                "domain": domain,
                "scheme": parsed.scheme,
                "signals": signals,
                "disclaimer": "Domain matches a known official brand domain. Still verify the full URL and never share OTP/passwords.",
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }

        if parsed.scheme in ("data", "javascript", ""):
            signals.append({"signal": "Dangerous scheme", "weight": 30, "description": "Non-HTTP scheme can execute scripts or hide intent"})
            score += 30

        if "@" in (url):
            signals.append({"signal": "Embedded credentials/@ in URL", "weight": 25, "description": "URL contains an @ symbol which can mislead about the real host"})
            score += 25

        if parsed.scheme != "https":
            signals.append({"signal": "No HTTPS", "weight": 10, "description": "The site does not use HTTPS encryption"})
            score += 10

        suspicious_tlds = [".xyz", ".top", ".club", ".tk", ".ml", ".ga", ".cf", ".gq", ".buzz", ".icu", ".work", ".loan", ".click", ".country", ".stream", ".download", ".racing", ".science"]
        if any(domain.endswith(tld) for tld in suspicious_tlds):
            signals.append({"signal": "Suspicious TLD", "weight": 15, "description": "Domain uses a top-level domain commonly associated with scams"})
            score += 15

        shorteners = ["bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "rb.gy", "cutt.ly", "shorturl.at", "rebrand.ly"]
        if any(s in domain for s in shorteners):
            signals.append({"signal": "URL shortener", "weight": 15, "description": "Shortened URLs hide the final destination and are frequently abused"})
            score += 15

        norm_domain = normalize_domain(domain)
        for brand, legit in KNOWN_BRANDS.items():
            if brand in norm_domain and domain != legit and not domain.endswith("." + legit):
                sub_parts = domain.split(".")
                if brand in sub_parts and not domain.endswith(legit):
                    signals.append({"signal": f"Brand-impersonation subdomain ({brand})", "weight": 30, "description": f"'{brand}' used as a subdomain of an unrelated host to impersonate {legit}"})
                    score += 30
                    break
                if brand in norm_domain.replace("." + legit, ""):
                    signals.append({"signal": f"Lookalike brand domain ({brand})", "weight": 25, "description": f"Domain resembles {legit} but is not the official domain"})
                    score += 25
                    break

        homoglyphs = ["а", "е", "о", "р", "с", "х", "у", "і", "ԛ", "ɡ", "ɢ"]
        if any(h in domain for h in homoglyphs):
            signals.append({"signal": "Homoglyph characters", "weight": 20, "description": "Domain contains characters that mimic Latin letters (unicode homoglyphs)"})
            score += 20

        if re.search(r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}", domain) and not domain.startswith("www."):
            signals.append({"signal": "IP address URL", "weight": 20, "description": "Direct IP address URL is often suspicious"})
            score += 20

        sensitive_paths = ["/login", "/signin", "/verify", "/account", "/password", "/otp", "/secure", "/update", "/confirm", "/otp-verify", "/kyc", "/reset"]
        if any(p in path for p in sensitive_paths):
            signals.append({"signal": "Sensitive path", "weight": 10, "description": "URL points to a page that may collect credentials"})
            score += 10

        if "otp" in query or "password" in query or "token" in query:
            signals.append({"signal": "Credential params in query", "weight": 10, "description": "URL query contains credential-related parameters"})
            score += 10

        if ":" in domain.split("/")[0][domain.split("/")[0].find("]")+1:] if "]" in domain else (":" in domain.replace(":", "", 1) if domain.count(":") > 1 else False):
            pass
        if domain.count(":") > 1 or (domain.count(":") == 1 and not domain.endswith(":80") and not domain.endswith(":443") and "localhost" not in domain):
            signals.append({"signal": "Unusual port number", "weight": 10, "description": "Non-standard port in URL is often used by phishing hosts"})
            score += 10

        if domain.count(".") >= 3:
            signals.append({"signal": "Excessive subdomains", "weight": 10, "description": "Many subdomains can be used to impersonate brands (e.g. brand.phishing.com)"})
            score += 10

        if len(domain) > 30:
            signals.append({"signal": "Unusually long domain", "weight": 8, "description": "Very long domain names are often used to hide intent"})
            score += 8

        score = min(100, score)
        if score >= 80:
            level = "CRITICAL"
        elif score >= 55:
            level = "HIGH"
        elif score >= 25:
            level = "MEDIUM"
        else:
            level = "LOW"
        result = {
            "verdict": "HIGH_RISK" if level in ["HIGH", "CRITICAL"] else "MEDIUM_RISK" if level == "MEDIUM" else "LOW_RISK",
            "risk_score": score,
            "risk_level": level,
            "url": url,
            "domain": domain,
            "scheme": parsed.scheme,
            "signals": signals,
            "disclaimer": "URL analysis is based on structural signals only. A low score does not guarantee a site is safe; verify via official channels.",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        if level in ["HIGH", "CRITICAL"]:
            result["cybercrime_reporting"] = self._get_cybercrime_reporting("phishing", "url", url)
        return result

    def analyze_screenshot(self, file) -> Dict[str, Any]:
        logger.info(f"Analyzing screenshot: {file.filename}")
        try:
            import pytesseract
            from PIL import Image
            import io
            image = Image.open(io.BytesIO(file.read()))
            text = pytesseract.image_to_string(image)
            if not text or len(text.strip()) < 5:
                return {
                    "verdict": "INSUFFICIENT_EVIDENCE",
                    "error": "Unable to read text from the image. Please upload a clearer image or paste the message.",
                    "risk_score": 0,
                    "risk_level": "UNKNOWN",
                    "confidence": 0
                }
            return self.analyze_text(text)
        except ImportError:
            return {
                "verdict": "ERROR",
                "error": "OCR is not installed. Please install pytesseract and tesseract-ocr.",
                "risk_score": 0,
                "risk_level": "UNKNOWN"
            }
        except Exception as e:
            return {
                "verdict": "ERROR",
                "error": f"Failed to process screenshot: {str(e)}",
                "risk_score": 0,
                "risk_level": "UNKNOWN"
            }

    def analyze_conversation(self, messages: List[Dict], language: str = "en") -> Dict[str, Any]:
        logger.info(f"Analyzing conversation with {len(messages)} messages")
        if not messages:
            return {"error": "Empty conversation"}
        stages = []
        all_indicators = {}
        for idx, msg in enumerate(messages):
            text = msg.get("text", msg.get("message", "")) if isinstance(msg, dict) else str(msg)
            sender = msg.get("sender", "unknown") if isinstance(msg, dict) else "unknown"
            indicators = self._detect_social_engineering(text)
            stage_name = "Initial Contact"
            if any(i in indicators for i in ["otp_harvest", "password_harvest"]):
                stage_name = "Credential Harvesting"
            elif "payment_request" in indicators:
                stage_name = "Payment Request"
            elif any(i in indicators for i in ["authority", "fear", "urgency"]):
                stage_name = "Impersonation & Pressure"
            elif "reward_bait" in indicators:
                stage_name = "Reward Baiting"
            stages.append({
                "stage": idx + 1,
                "name": stage_name,
                "sender": sender,
                "indicators": list(indicators.keys()),
                "text_preview": text[:100] + "..." if len(text) > 100 else text
            })
            for ind, data in indicators.items():
                if ind not in all_indicators:
                    all_indicators[ind] = data
                else:
                    all_indicators[ind]["score"] = max(all_indicators[ind]["score"], data["score"])
        full_text = " ".join([m.get("text", m.get("message", "")) if isinstance(m, dict) else str(m) for m in messages])
        category, cat_conf = self._classify_category(full_text, all_indicators)
        risk_score, risk_level, confidence = self._calculate_risk_score(all_indicators, category, text=full_text)
        escalation = any("Payment" in s["name"] for s in stages) and any("Credential" in s["name"] for s in stages)
        return {
            "verdict": "SCAM_ESCALATION_DETECTED" if escalation else "SCAM_DETECTED" if risk_level in ["HIGH", "CRITICAL"] else "SUSPICIOUS" if risk_level == "MEDIUM" else "LOW_RISK",
            "risk_score": risk_score,
            "risk_level": risk_level,
            "confidence": confidence,
            "category": category,
            "language": language,
            "attack_chain": stages,
            "social_engineering": {
                indicator: {
                    "level": "HIGH" if data["score"] >= 3 else "MEDIUM" if data["score"] == 2 else "LOW",
                    "description": data["description"]
                }
                for indicator, data in all_indicators.items()
            },
            "detected_indicators": [i.replace("_", " ").title() for i in all_indicators],
            "safety_instructions": self._get_safety_instructions(risk_level, all_indicators),
            "next_actions": self._get_next_actions(category, risk_level),
            "escalation_detected": escalation,
            "disclaimer": "Conversation analysis identifies psychological manipulation patterns. Always verify independently.",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "model_version": "2.0.0-rule-based+ml"
        }

detector = ScamDetector()
