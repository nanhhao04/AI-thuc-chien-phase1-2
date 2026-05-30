"""
Step 4 — Guardrails AI Validators
=================================
TASK:
  1. Implement PII Detector validator (Redact email, phone, SSN, CC)
  2. Implement JSON Formatter validator with auto-repair
  3. Test both on synthetic strings

DELIVERABLE: Console logs showing [REDACTED] for PII and fixed JSON.
"""

import re
import json
from guardrails import Guard, OnFailAction, Validator, register_validator
from guardrails.validators import PassResult, FailResult

# ── 1. Validator A: PII Detector ──────────────────────────────────────────
@register_validator(name="custom/pii-detector", data_type="string")
class PIIDetector(Validator):
    """
    Detects and redacts PII: email, phone (US), SSN, and Credit Cards.
    """
    def validate(self, value, metadata):
        # Regex patterns
        patterns = {
            "email": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
            "phone": r"(\+?\d{1,2}\s?)?(\(?\d{3}\)?[\s.-]?)?\d{3}[\s.-]?\d{4}",
            "ssn":   r"\d{3}-\d{2}-\d{4}",
            "cc":    r"\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}"
        }
        
        redacted = value
        found_pii = False
        
        for pii_type, pattern in patterns.items():
            if re.search(pattern, redacted):
                found_pii = True
                redacted = re.sub(pattern, "[REDACTED]", redacted)
        
        if found_pii:
            return FailResult(
                error_message="PII detected in output",
                fix_value=redacted
            )
        
        return PassResult()

# ── 2. Validator B: JSON Formatter ────────────────────────────────────────
@register_validator(name="custom/json-repair", data_type="string")
class JSONRepairValidator(Validator):
    """
    Checks if output is valid JSON and attempts repair.
    """
    def validate(self, value, metadata):
        text = value.strip()
        # print(f"  [DEBUG] Validating: {text[:30]}...")
        
        # 1. Try direct parse
        try:
            json.loads(text)
            return PassResult()
        except:
            pass
            
        # 2. Try auto-repair
        repaired = text
        # Remove markdown fences
        repaired = re.sub(r"^```(?:json)?\s*", "", repaired)
        repaired = re.sub(r"\s*```$", "", repaired)
        repaired = repaired.strip()
        
        # Fix single quotes
        repaired = repaired.replace("'", '"')
        
        # Remove trailing commas
        repaired = re.sub(r",\s*([\]}])", r"\1", repaired)
        
        try:
            parsed = json.loads(repaired)
            # print(f"  [DEBUG] Repair successful: {json.dumps(parsed)[:30]}...")
            return FailResult(
                error_message="JSON repaired",
                fix_value=json.dumps(parsed)
            )
        except Exception as e:
            # print(f"  [DEBUG] Repair failed: {e}")
            error_json = json.dumps({
                "error": "Failed to parse JSON after repair",
                "raw_output": text[:100]
            })
            return FailResult(
                error_message=f"JSON Parse Error: {str(e)}",
                fix_value=error_json
            )

# ── 3. Test Function ────────────────────────────────────────────────────────
def run_demo():
    print("=" * 60)
    print("  Step 4: Guardrails AI Validators")
    print("=" * 60)

    # --- Test PII ---
    print("\n--- Testing PIIDetector ---")
    pii_guard = Guard().use(PIIDetector(on_fail=OnFailAction.FIX))
    
    test_pii_strings = [
        "Hello, my email is test@example.com and my phone is 555-0199.",
        "Secure message: my SSN is 123-45-6789.",
        "Payment info: Card 1234 5678 1234 5678.",
        "This is a clean string with no sensitive data."
    ]
    
    for s in test_pii_strings:
        res = pii_guard.validate(s)
        print(f"Input : {s}")
        print(f"Output: {res.validated_output}\n")

    # --- Test JSON ---
    print("\n--- Testing JSONRepairValidator ---")
    json_guard = Guard().use(JSONRepairValidator(on_fail=OnFailAction.FIX))
    
    test_json_strings = [
        '{"status": "ok", "code": 200}',               # Valid
        '```json\n{"status": "fenced"}\n```',           # Fenced
        "{'status': 'single-quoted', 'val': 10}",       # Single quotes
        '{"status": "trailing-comma", "data": [1, 2,],}', # Trailing commas
        "Not a JSON at all"                            # Broken
    ]
    
    for s in test_json_strings:
        res = json_guard.validate(s)
        print(f"Input : {s}")
        print(f"Output: {res.validated_output}\n")

if __name__ == "__main__":
    run_demo()
