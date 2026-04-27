import json
import os
import re
import tempfile
import base64
from functools import wraps
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from i18n_config import DEFAULT_LANGUAGE, LANGUAGE_NAMES, SUPPORTED_LANGUAGES, UI_TRANSLATIONS

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "laws.json"
LAWYER_DATA_FILE = BASE_DIR / "data" / "lawyers.json"
USER_DATA_FILE = BASE_DIR / "data" / "users.json"
USER_DOCUMENTS_FILE = BASE_DIR / "data" / "user_documents.json"
UPLOAD_DIR = BASE_DIR / "uploads"
LOCAL_ENV_FILE = BASE_DIR / ".env.local"
LAWYER_SPECIALIZATIONS = [
    "Divorce",
    "Family",
    "Criminal",
    "Civil",
    "Property",
    "Corporate",
    "Labour",
    "Consumer",
    "Cyber",
    "Tax",
    "Immigration",
    "Intellectual Property",
    "Banking",
    "Insurance",
    "Constitutional",
]

# ============================================
# DOCUMENT TEMPLATES FOR USERS
# ============================================
DOCUMENT_TEMPLATES = {
    "rent_agreement": {
        "id": "rent_agreement",
        "name": "Rental Agreement",
        "description": "Create a legal rental agreement between landlord and tenant.",
        "fields": [
            {"name": "landlord_name", "label": "Landlord Name", "type": "text"},
            {"name": "tenant_name", "label": "Tenant Name", "type": "text"},
            {"name": "property_address", "label": "Property Address", "type": "textarea"},
            {"name": "monthly_rent", "label": "Monthly Rent Amount (₹)", "type": "number"},
            {"name": "deposit_amount", "label": "Security Deposit (₹)", "type": "number"},
            {"name": "lease_period", "label": "Lease Period (months)", "type": "number"},
            {"name": "start_date", "label": "Start Date", "type": "date"},
        ],
        "template": """RENTAL AGREEMENT

This Rental Agreement ("Agreement") is entered into on {{start_date}} between:

LANDLORD:
Name: {{landlord_name}}

TENANT:
Name: {{tenant_name}}

PROPERTY DETAILS:
Address: {{property_address}}

TERMS AND CONDITIONS:
1. Monthly Rent: ₹{{monthly_rent}}
2. Security Deposit: ₹{{deposit_amount}}
3. Lease Duration: {{lease_period}} months
4. Lease Commencement Date: {{start_date}}
5. Payment: Rent shall be paid by {{start_date}} of each month

OBLIGATIONS OF LANDLORD:
- Maintain the property in habitable condition
- Ensure all utilities are in working order
- Respect the tenant's right to peaceful enjoyment

OBLIGATIONS OF TENANT:
- Pay rent on time
- Maintain the property in good condition
- Follow all rules and regulations
- Give proper notice before vacating

TERMINATION:
Either party may terminate this agreement by providing 30 days' written notice.

RENEWAL:
This agreement may be renewed by mutual consent of both parties.

DISPUTE RESOLUTION:
Any disputes shall be resolved through mutual negotiation or legal proceedings as per Indian law.

SIGNATURES:
Landlord: _________________ Date: _________
Tenant: _________________ Date: _________
Witnesses: _________________ Date: _________"""
    },
    "simple_contract": {
        "id": "simple_contract",
        "name": "Simple Contract",
        "description": "Create a basic service or sale contract.",
        "fields": [
            {"name": "service_type", "label": "Service/Item Type", "type": "text"},
            {"name": "party_a_name", "label": "Party A Name", "type": "text"},
            {"name": "party_b_name", "label": "Party B Name", "type": "text"},
            {"name": "consideration", "label": "Consideration Amount (₹)", "type": "number"},
            {"name": "contract_date", "label": "Contract Date", "type": "date"},
            {"name": "delivery_date", "label": "Delivery/Completion Date", "type": "date"},
            {"name": "terms", "label": "Key Terms & Conditions", "type": "textarea"},
        ],
        "template": """SIMPLE CONTRACT

This Contract is entered into on {{contract_date}} between:

PARTY A: {{party_a_name}}
PARTY B: {{party_b_name}}

SUBJECT MATTER:
{{service_type}}

CONSIDERATION:
Party A agrees to pay Party B a sum of ₹{{consideration}} for the above service/item.

DELIVERY/COMPLETION DATE:
{{delivery_date}}

TERMS AND CONDITIONS:
{{terms}}

PAYMENT TERMS:
1. Payment shall be made upon completion/delivery
2. Payment method: As agreed between parties

REMEDIES:
In case of breach, the aggrieved party may seek legal remedies as per Indian Contract Act, 1872.

GOVERNING LAW:
This contract shall be governed by the laws of India.

SIGNATURES:
Party A: _________________ Date: _________
Party B: _________________ Date: _________
Witnesses: _________________ Date: _________"""
    },
    "affidavit": {
        "id": "affidavit",
        "name": "Affidavit",
        "description": "Create a legal affidavit for sworn statements.",
        "fields": [
            {"name": "deponent_name", "label": "Deponent Name (Your Name)", "type": "text"},
            {"name": "deponent_age", "label": "Age", "type": "number"},
            {"name": "deponent_address", "label": "Address", "type": "textarea"},
            {"name": "occupation", "label": "Occupation", "type": "text"},
            {"name": "statement", "label": "Statement (What you are swearing)", "type": "textarea"},
            {"name": "affidavit_date", "label": "Affidavit Date", "type": "date"},
        ],
        "template": """AFFIDAVIT

I, {{deponent_name}}, son/daughter of ........................, aged about {{deponent_age}} years,
residing at {{deponent_address}}, and by occupation {{occupation}},
do hereby solemnly affirm and state as follows:

STATEMENT:
{{statement}}

I am making this affidavit in support of [mention purpose - court case, document verification, etc.].

I hereby declare that the contents of this affidavit are true to my knowledge and belief.

VERIFICATION:
Verified on this {{affidavit_date}} at [place].

SIGNATURE OF DEPONENT:
_______________________
({{deponent_name}})

SIGNATURE OF NOTARY/MAGISTRATE:
_______________________
[Notary/Magistrate Stamp]
Date: {{affidavit_date}}"""
    },
    "partnership_agreement": {
        "id": "partnership_agreement",
        "name": "Partnership Agreement",
        "description": "Create a partnership agreement for business partners.",
        "fields": [
            {"name": "partner1_name", "label": "Partner 1 Name", "type": "text"},
            {"name": "partner2_name", "label": "Partner 2 Name", "type": "text"},
            {"name": "business_name", "label": "Business Name", "type": "text"},
            {"name": "business_type", "label": "Type of Business", "type": "text"},
            {"name": "capital_partner1", "label": "Partner 1 Capital (₹)", "type": "number"},
            {"name": "capital_partner2", "label": "Partner 2 Capital (₹)", "type": "number"},
            {"name": "profit_share", "label": "Profit Sharing Ratio (e.g., 50:50)", "type": "text"},
            {"name": "agreement_date", "label": "Agreement Date", "type": "date"},
        ],
        "template": """PARTNERSHIP AGREEMENT

This Partnership Agreement is entered into on {{agreement_date}} between:

PARTNER 1: {{partner1_name}}
PARTNER 2: {{partner2_name}}

1. BUSINESS:
The parties hereby agree to enter into partnership for {{business_type}} business under the name {{business_name}}.

2. CAPITAL CONTRIBUTION:
- {{partner1_name}}: ₹{{capital_partner1}}
- {{partner2_name}}: ₹{{capital_partner2}}

3. PROFIT AND LOSS:
Profits and losses shall be shared in the ratio: {{profit_share}}

4. MANAGEMENT:
Both partners shall have equal rights in management unless otherwise agreed.

5. DUTIES:
Each partner shall:
- Act in good faith and in the best interest of the partnership
- Not engage in competing business without consent
- Maintain proper accounts and records

6. DISPUTES:
Any disputes shall be resolved through arbitration or legal proceedings.

7. DISSOLUTION:
In case of death or withdrawal of a partner, the partnership may be dissolved.

8. AMENDMENTS:
This agreement may be amended with written consent of all partners.

SIGNATURES:
Partner 1: _________________ Date: _________
Partner 2: _________________ Date: _________
Witnesses: _________________ Date: _________"""
    },
    "loan_agreement": {
        "id": "loan_agreement",
        "name": "Loan Agreement",
        "description": "Create a loan agreement between lender and borrower.",
        "fields": [
            {"name": "lender_name", "label": "Lender Name", "type": "text"},
            {"name": "borrower_name", "label": "Borrower Name", "type": "text"},
            {"name": "loan_amount", "label": "Loan Amount (₹)", "type": "number"},
            {"name": "interest_rate", "label": "Interest Rate (% per annum)", "type": "number"},
            {"name": "loan_tenure", "label": "Loan Tenure (months)", "type": "number"},
            {"name": "repayment_date", "label": "First Repayment Date", "type": "date"},
            {"name": "loan_date", "label": "Loan Date", "type": "date"},
        ],
        "template": """LOAN AGREEMENT

This Loan Agreement is entered into on {{loan_date}} between:

LENDER: {{lender_name}}
BORROWER: {{borrower_name}}

1. LOAN AMOUNT:
The Lender agrees to loan a sum of ₹{{loan_amount}} to the Borrower.

2. INTEREST RATE:
The loan shall carry an interest rate of {{interest_rate}}% per annum.

3. LOAN DURATION:
Loan tenure: {{loan_tenure}} months from {{loan_date}}

4. REPAYMENT SCHEDULE:
First repayment due on {{repayment_date}}, followed by monthly instalments.

5. MONTHLY INSTALMENT:
Calculated as per amortization schedule based on principal, interest, and tenure.

6. DEFAULT:
In case of default, the Lender reserves the right to:
- Charge additional interest at 2% per annum on overdue amount
- Recover the amount through legal proceedings

7. PREPAYMENT:
The Borrower may prepay the loan without penalty.

8. SECURITY:
The Borrower may provide security/collateral as mutually agreed.

9. OBLIGATIONS OF BORROWER:
- Pay instalments on time
- Maintain the financed asset (if any)
- Inform Lender of any change in financial situation

10. DISPUTES:
Any disputes shall be governed by Indian law and resolved through arbitration.

SIGNATURES:
Lender: _________________ Date: _________
Borrower: _________________ Date: _________
Witnesses: _________________ Date: _________"""
    }
}



app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
app.config["UPLOAD_FOLDER"] = str(UPLOAD_DIR)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "nyayaai-lawyer-directory-dev-key")
app.config["JSON_AS_ASCII"] = False
MAX_UPLOAD_SIZE_MB = app.config["MAX_CONTENT_LENGTH"] // (1024 * 1024)
DEFAULT_GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def load_local_env():
    if not LOCAL_ENV_FILE.exists():
        return

    for raw_line in LOCAL_ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'\"")
        if key and key not in os.environ:
            os.environ[key] = value


load_local_env()


def get_current_language():
    requested = ensure_text(request.args.get("lang") if request else "", "")
    if requested in SUPPORTED_LANGUAGES:
        session["language"] = requested
        return requested

    session_language = ensure_text(session.get("language"), DEFAULT_LANGUAGE)
    if session_language in SUPPORTED_LANGUAGES:
        return session_language

    session["language"] = DEFAULT_LANGUAGE
    return DEFAULT_LANGUAGE


def translate_ui(key, language=None):
    language = language or get_current_language()
    return UI_TRANSLATIONS.get(language, UI_TRANSLATIONS[DEFAULT_LANGUAGE]).get(
        key,
        UI_TRANSLATIONS[DEFAULT_LANGUAGE].get(key, key),
    )


def build_language_options():
    return [
        {
            "code": code,
            "label": meta["label"],
            "native": meta["native"],
        }
        for code, meta in SUPPORTED_LANGUAGES.items()
    ]


def safe_next_path(raw_target):
    target = ensure_text(raw_target, "/")
    parsed = urlparse(target)
    if parsed.scheme or parsed.netloc:
        return "/"
    return parsed.path or "/"


def detect_language(text):
    sample = ensure_text(text, "")
    if not sample:
        return DEFAULT_LANGUAGE
    if re.search(r"[\u0980-\u09FF]", sample):
        return "bn"
    if re.search(r"[\u0900-\u097F]", sample):
        return "hi"
    return DEFAULT_LANGUAGE


def resolve_output_language(user_text="", requested_language=None):
    requested_language = ensure_text(requested_language or "", "")
    detected = detect_language(user_text)
    if detected != DEFAULT_LANGUAGE:
        return detected
    if requested_language in SUPPORTED_LANGUAGES:
        return requested_language
    return DEFAULT_LANGUAGE


def call_gemini(prompt):
    api_key = get_gemini_api_key()
    if not api_key:
        return ""

    from google import genai

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=DEFAULT_GEMINI_MODEL,
        contents=prompt,
    )
    return ensure_text(getattr(response, "text", ""), "")


def gemini_json(prompt):
    raw = call_gemini(prompt)
    return json.loads(clean_json_text(raw or ""))


def translate_text(text, target_language):
    target_language = ensure_text(target_language, DEFAULT_LANGUAGE)
    if target_language == DEFAULT_LANGUAGE or not ensure_text(text, ""):
        return ensure_text(text, "")

    try:
        payload = gemini_json(
            "Translate the following legal-information text into "
            f"{LANGUAGE_NAMES.get(target_language, 'English')}. Preserve headings, numbering, bullets, section numbers, "
            "IPC/BNS references, and legal caution. Return ONLY valid JSON with key text.\n\n"
            f"Text:\n{text}"
        )
        return ensure_text(payload.get("text"), text)
    except Exception:
        return ensure_text(text, "")


def translate_law_results(results, target_language):
    if target_language == DEFAULT_LANGUAGE or not results:
        return results

    translated = []
    for item in results:
        cloned = dict(item)
        for field in ("title", "description", "purpose", "context", "penalty"):
            cloned[field] = translate_text(item.get(field, ""), target_language)
        translated.append(cloned)
    return translated


def translate_document_result(result, target_language):
    if target_language == DEFAULT_LANGUAGE or not result:
        return result

    translated = dict(result)
    for field in ("summary", "document_type", "document_reason", "extracted_preview"):
        translated[field] = translate_text(result.get(field, ""), target_language)

    for field in ("obligations", "rights", "risks", "document_clues", "extraction_issues", "resolution_steps"):
        translated[field] = [translate_text(item, target_language) for item in result.get(field, [])]

    return translated


def normalize_multilingual_search_query(query):
    text = ensure_text(query)
    if not text:
        return ""

    if detect_language(text) == DEFAULT_LANGUAGE:
        return text

    try:
        payload = gemini_json(
            "Convert this Indian legal search query into a concise English legal search phrase suitable for matching a "
            "BNS/IPC dataset. Keep section numbers, article numbers, and law names exact. Return ONLY valid JSON with key query.\n\n"
            f"Query:\n{text}"
        )
        return ensure_text(payload.get("query"), text)
    except Exception:
        return text


def load_law_data():
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


LAW_DATA = load_law_data()


def load_lawyer_data():
    if not LAWYER_DATA_FILE.exists():
        return []
    with LAWYER_DATA_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_lawyer_data(lawyers):
    with LAWYER_DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(lawyers, file, ensure_ascii=False, indent=2)


def init_lawyer_db():
    if not LAWYER_DATA_FILE.exists():
        save_lawyer_data([])


def generate_lawyer_id():
    lawyers = load_lawyer_data()
    if not lawyers:
        return "LAW-1001"

    numeric_ids = []
    for lawyer in lawyers:
        match = re.search(r"(\d+)$", ensure_text(lawyer.get("lawyer_id")))
        if match:
            numeric_ids.append(int(match.group(1)))

    next_number = (max(numeric_ids) + 1) if numeric_ids else 1001
    return f"LAW-{next_number}"


def lawyer_row_to_dict(row):
    if row is None:
        return None

    return {
        "lawyer_id": row["lawyer_id"],
        "name": row["name"],
        "address": row["address"],
        "phone": row["phone"],
        "location": row["location"],
        "specialization": row["specialization"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def get_lawyer_by_id(lawyer_id):
    normalized_id = ensure_text(lawyer_id).upper()
    for lawyer in load_lawyer_data():
        if ensure_text(lawyer.get("lawyer_id")).upper() == normalized_id:
            return lawyer
    return None


def validate_lawyer_form(form_data):
    name = ensure_text(form_data.get("name"))
    address = ensure_text(form_data.get("address"))
    phone = ensure_text(form_data.get("phone"))
    specialization = ensure_text(form_data.get("specialization"))

    errors = []
    if len(name) < 2:
        errors.append("Name must contain at least 2 characters.")
    if len(address) < 8:
        errors.append("Address must contain at least 8 characters.")
    if len(phone) < 10:
        errors.append("Phone number must contain at least 10 digits or characters.")
    if len(specialization) < 3:
        errors.append("Specialization must contain at least 3 characters.")

    return {
        "name": name,
        "address": address,
        "phone": phone,
        "location": extract_location_from_address(address),
        "specialization": specialization,
        "errors": errors,
    }


def extract_location_from_address(address):
    cleaned = ensure_text(address)
    if not cleaned:
        return ""

    parts = [segment.strip() for segment in re.split(r"[,|\n]", cleaned) if segment.strip()]
    if parts:
        return parts[-1]
    return cleaned


# ============================================
# USER DATA MANAGEMENT FUNCTIONS (Mirror of Lawyer Functions)
# ============================================

def load_user_data():
    if not USER_DATA_FILE.exists():
        return []
    with USER_DATA_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_user_data(users):
    with USER_DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(users, file, ensure_ascii=False, indent=2)


def load_user_documents():
    if not USER_DOCUMENTS_FILE.exists():
        return []
    with USER_DOCUMENTS_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_user_documents(documents):
    with USER_DOCUMENTS_FILE.open("w", encoding="utf-8") as file:
        json.dump(documents, file, ensure_ascii=False, indent=2)


def generate_user_id():
    """Generate unique user ID in format USR-YYYY-NNN"""
    users = load_user_data()
    if not users:
        return "USR-2026-001"

    numeric_ids = []
    for user in users:
        match = re.search(r"(\d+)$", ensure_text(user.get("user_id")))
        if match:
            numeric_ids.append(int(match.group(1)))

    next_number = (max(numeric_ids) + 1) if numeric_ids else 1
    return f"USR-2026-{next_number:03d}"


def get_user_by_email(email):
    """Get user by email (case-insensitive)"""
    normalized_email = ensure_text(email).lower()
    for user in load_user_data():
        if ensure_text(user.get("email")).lower() == normalized_email:
            return user
    return None


def get_user_by_id(user_id):
    """Get user by user_id"""
    normalized_id = ensure_text(user_id).upper()
    for user in load_user_data():
        if ensure_text(user.get("user_id")).upper() == normalized_id:
            return user
    return None


def validate_user_form(form_data):
    """Validate user registration form data"""
    email = ensure_text(form_data.get("email")).strip().lower()
    full_name = ensure_text(form_data.get("full_name")).strip()
    phone = ensure_text(form_data.get("phone")).strip()
    password = ensure_text(form_data.get("password")).strip()
    confirm_password = ensure_text(form_data.get("confirm_password")).strip()

    errors = []

    # Email validation
    if not email or "@" not in email or len(email) < 5:
        errors.append("Valid email address is required.")
    elif get_user_by_email(email):
        errors.append("Email already registered. Please use a different email or log in.")

    # Name validation
    if len(full_name) < 2:
        errors.append("Full name must contain at least 2 characters.")

    # Phone validation (if provided)
    if phone and len(phone) < 10:
        errors.append("Phone number must contain at least 10 digits.")

    # Password validation
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long.")
    if password != confirm_password:
        errors.append("Passwords do not match.")

    return {
        "email": email,
        "full_name": full_name,
        "phone": phone,
        "password": password,
        "errors": errors,
    }


def get_user_documents(user_id):
    """Get all documents for a specific user"""
    documents = load_user_documents()
    return [doc for doc in documents if doc.get("user_id") == user_id]


def generate_document_id():
    """Generate unique document ID in format DOC-2026-NNN"""
    documents = load_user_documents()
    if not documents:
        return "DOC-2026-001"

    numeric_ids = []
    for doc in documents:
        match = re.search(r"(\d+)$", ensure_text(doc.get("doc_id")))
        if match:
            numeric_ids.append(int(match.group(1)))

    next_number = (max(numeric_ids) + 1) if numeric_ids else 1
    return f"DOC-2026-{next_number:03d}"


def get_document_by_id(doc_id):
    """Get document by doc_id"""
    documents = load_user_documents()
    for doc in documents:
        if doc.get("doc_id") == doc_id:
            return doc
    return None


def generate_document_with_gemini(template_type, form_data):
    """Use Gemini API to fill a document template with user data

    Args:
        template_type: ID of the template (e.g., 'rent_agreement')
        form_data: Dict with field values from the form

    Returns:
        Generated document content (string) or error message
    """
    if template_type not in DOCUMENT_TEMPLATES:
        return None, "Invalid template type"

    template = DOCUMENT_TEMPLATES[template_type]

    # Build form data summary for the prompt
    form_summary = "\n".join([
        f"- {field['label']}: {form_data.get(field['name'], '')}"
        for field in template['fields']
    ])

    prompt = f"""You are a legal document drafting assistant. Complete the following legal template with the information provided. Generate realistic, legally appropriate content in Indian legal context. Return ONLY the completed document text without any markdown formatting or additional explanation.

Template:
{template['template']}

Information provided:
{form_summary}

Generate the completed document with all {{{{PLACEHOLDERS}}}} filled in:"""

    try:
        api_key = get_gemini_api_key()
        if not api_key:
            return None, "Gemini API key not configured"

        result = call_gemini(prompt)
        if result and result.strip():
            return result.strip(), None
        else:
            return None, "No response from Gemini API"
    except Exception as e:
        return None, f"Error generating document: {str(e)}"





def login_required(user_type="lawyer"):
    """Decorator for protecting routes with authentication.

    Args:
        user_type: "lawyer" (default) or "user"
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(*args, **kwargs):
            if user_type == "user":
                if not session.get("user_id"):
                    return redirect(url_for("user_login"))
            else:  # lawyer (default)
                if not session.get("lawyer_id"):
                    return redirect(url_for("lawyer_login"))
            return view_func(*args, **kwargs)
        return wrapped_view

    # Support both @login_required and @login_required() syntax
    if callable(user_type):
        view_func = user_type
        user_type = "lawyer"
        return decorator(view_func)
    return decorator


def normalize(value):
    return re.sub(r"\s+", " ", value.strip().lower())


def contains_any(text, terms):
    return any(term in text for term in terms)


def clean_json_text(raw_text):
    if not raw_text:
        return ""

    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def ensure_text(value, fallback=""):
    if value is None:
        return fallback
    if isinstance(value, str):
        text = value.strip()
        return text or fallback
    if isinstance(value, (list, tuple)):
        flattened = " ".join(str(item).strip() for item in value if str(item).strip())
        return flattened or fallback
    text = str(value).strip()
    return text or fallback


def ensure_string_list(value, fallback):
    if isinstance(value, str):
        items = [segment.strip(" -\t\r\n") for segment in re.split(r"[\r\n,;]+", value) if segment.strip(" -\t\r\n")]
        return items or list(fallback)

    if isinstance(value, (list, tuple, set)):
        items = []
        for item in value:
            text = ensure_text(item, "").strip(" -\t\r\n")
            if text:
                items.append(text)
        return items or list(fallback)

    text = ensure_text(value, "").strip(" -\t\r\n")
    if text:
        return [text]
    return list(fallback)


def ensure_confidence(value):
    confidence = ensure_text(value, "low").lower()
    if confidence in {"low", "medium", "high"}:
        return confidence
    return "low"


def get_gemini_api_key():
    return os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")


def get_service_status():
    gemini_enabled = bool(get_gemini_api_key())
    openai_enabled = bool(os.getenv("OPENAI_API_KEY"))
    tesseract_ready = bool(configure_tesseract())

    if gemini_enabled:
        analyzer_title = "Gemini PDF analysis is enabled"
        analyzer_detail = "Uploaded PDFs can be sent to Gemini first for direct document understanding."
        analyzer_tone = "ready"
    else:
        analyzer_title = "Gemini PDF analysis is not enabled"
        analyzer_detail = "Set GEMINI_API_KEY or GOOGLE_API_KEY to enable direct Gemini document analysis."
        analyzer_tone = "warning"

    return {
        "gemini_enabled": gemini_enabled,
        "openai_enabled": openai_enabled,
        "tesseract_enabled": tesseract_ready,
        "analyzer_title": analyzer_title,
        "analyzer_detail": analyzer_detail,
        "analyzer_tone": analyzer_tone,
    }

LANGUAGE_LABELS = {"en": "English", "bn": "বাংলা", "hi": "हिन्दी"}

MULTILINGUAL_QUERY_MAP = {
    "bn": {
        "উকিল": "lawyer",
        "আসানসোল": "Asansol",
        "কলকাতা": "Kolkata",
        "বিচ্ছেদ": "Divorce",
        "পিতৃত্ব": "Family",
        "পরিবার": "Family",
        "অপরাধ": "Criminal",
        "সাইবার": "Cyber",
        "ট্যাক্স": "Tax",
        "অভিযোগ": "Charges",
        "খেতাব": "Property",
        "সম্পত্তি": "Property",
        "কর্স": "Corporate",
        "অভিযোগ": "complaint",
        "তলাক": "Divorce",
    },
    "hi": {
        "वकील": "lawyer",
        "असंसोल": "Asansol",
        "आसनसोल": "Asansol",
        "कोलकाता": "Kolkata",
        "तलाक": "Divorce",
        "परिवार": "Family",
        "अपराध": "Criminal",
        "साइबर": "Cyber",
        "कर": "Tax",
        "संपत्ति": "Property",
        "कॉर्पोरेट": "Corporate",
        "शिकायत": "complaint",
        "कानून": "law",
    },
}

MULTILINGUAL_SPECIALIZATION_MAP = {
    "bn": {
        "ডিভোর্স": "Divorce",
        "তলাক": "Divorce",
        "পুলিশ": "Criminal",
        "পরিবার": "Family",
        "সাইবার": "Cyber",
        "শ্রম": "Labour",
        "ব্যাংকিং": "Banking",
        "বীমা": "Insurance",
        "ভূমি": "Property",
        "আইপি": "Intellectual Property",
        "কর": "Tax",
    },
    "hi": {
        "तलाक": "Divorce",
        "परिवार": "Family",
        "अपराध": "Criminal",
        "साइबर": "Cyber",
        "श्रम": "Labour",
        "बैंकिंग": "Banking",
        "बीमा": "Insurance",
        "अचल": "Property",
        "आईपी": "Intellectual Property",
        "कर": "Tax",
    },
}

def normalize_language_code(language):
    if not language:
        return "en"
    code = language.strip().lower()
    if code.startswith("bn"):
        return "bn"
    if code.startswith("hi"):
        return "hi"
    return "en"


def detect_language_from_text(text):
    if not text:
        return "en"
    if re.search(r"[\u0980-\u09FF]", text):
        return "bn"
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    return "en"


def translate_query_to_english(query, language):
    if not query or language == "en":
        return query

    translation = query
    for original, replacement in MULTILINGUAL_QUERY_MAP.get(language, {}).items():
        translation = translation.replace(original, replacement)

    if translation != query:
        return translation

    api_key = get_gemini_api_key()
    if not api_key:
        return query

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        prompt = (
            "Translate the following user query into English. \n"
            "Keep proper names, locations, and lawyer specializations unchanged if possible. \n"
            "Answer only with the translated query text.\n\n"
            f"User query: {query}"
        )
        response = client.models.generate_content(
            model=DEFAULT_GEMINI_MODEL,
            contents=prompt,
        )
        translated = ensure_text(getattr(response, "text", ""), "").strip()
        return translated or query
    except Exception:
        return query


def translate_law_records(results, target_language):
    if target_language == "en" or not results:
        return results

    api_key = get_gemini_api_key()
    if not api_key:
        return results

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        payload = json.dumps(
            [
                {
                    "code": law.get("code", ""),
                    "section": law.get("section", ""),
                    "title": law.get("title", ""),
                    "description": law.get("description", ""),
                    "purpose": law.get("purpose", ""),
                    "context": law.get("context", ""),
                    "penalty": law.get("penalty", ""),
                }
                for law in results
            ],
            ensure_ascii=False,
        )
        prompt = (
            "Translate the following Indian law provisions into the requested language. "
            "Keep the code, section, and title unchanged. "
            "Return ONLY valid JSON with an array of objects containing code, section, title, description, purpose, context, and penalty.\n\n"
            f"Target language: {LANGUAGE_LABELS.get(target_language, 'English')}\n\n"
            f"Input data: {payload}"
        )
        response = client.models.generate_content(
            model=DEFAULT_GEMINI_MODEL,
            contents=prompt,
        )
        translated = json.loads(clean_json_text(getattr(response, "text", "") or ""))
        if isinstance(translated, list):
            return translated
    except Exception:
        pass

    return results


def search_laws(query, language="en"):
    query = normalize(query)
    if not query:
        return []

    query = translate_query_to_english(query, normalize_language_code(language))
    query = normalize(query)

    results = []
    for item in LAW_DATA:
        section = normalize(item.get("section", ""))
        code = normalize(item.get("code", ""))
        title = normalize(item.get("title", ""))
        haystack = " ".join(
            [code, section, title, normalize(item.get("keywords", "")), normalize(item.get("description", "")), normalize(item.get("context", ""))]
        ).strip()
        query_tokens = query.split()
        if not (query in haystack or all(token in haystack for token in query_tokens)):
            continue

        score = 0
        if query == section:
            score += 120
        if query == f"{code} {section}".strip():
            score += 110
        if section.startswith(query):
            score += 80
        if query in title:
            score += 40
        if query in haystack:
            score += 20
        score += sum(5 for token in query_tokens if token in haystack)
        results.append((score, item))

    results.sort(key=lambda entry: (-entry[0], entry[1].get("section", "")))
    return [item for _, item in results[:10]]


def parse_lawyer_query_with_fallback(user_text, language="en"):
    text = ensure_text(user_text)
    language = normalize_language_code(language)
    if language != "en":
        text = translate_query_to_english(text, language)

    lower_text = text.lower()

    specialization_aliases = {
        "divorce": "Divorce",
        "family": "Family",
        "criminal": "Criminal",
        "civil": "Civil",
        "property": "Property",
        "real estate": "Property",
        "corporate": "Corporate",
        "company": "Corporate",
        "labour": "Labour",
        "labor": "Labour",
        "consumer": "Consumer",
        "cyber": "Cyber",
        "tax": "Tax",
        "immigration": "Immigration",
        "ip": "Intellectual Property",
        "intellectual property": "Intellectual Property",
        "banking": "Banking",
        "insurance": "Insurance",
        "constitutional": "Constitutional",
    }

    specialization = ""
    for term, canonical in specialization_aliases.items():
        if term in lower_text:
            specialization = canonical
            break

    location = ""
    location_match = re.search(
        r"\b(?:in|at|near|from)\s+([a-zA-Z][a-zA-Z\s.-]{1,80})",
        text,
        flags=re.IGNORECASE,
    )
    if location_match:
        location = re.sub(r"\s+", " ", location_match.group(1)).strip(" .,-")

    return {
        "location": location,
        "specialization": specialization,
        "raw_query": text,
        "source": "fallback",
    }


def get_pdf_resolution_steps():
    status = get_service_status()
    steps = []
    if not status["gemini_enabled"]:
        steps.append("Set GEMINI_API_KEY or GOOGLE_API_KEY to enable Gemini PDF analysis.")
    if not status["tesseract_enabled"]:
        steps.append("Install Tesseract OCR and set TESSERACT_CMD if Windows cannot find it automatically.")
    if not status["openai_enabled"]:
        steps.append("Optionally set OPENAI_API_KEY to enable the OpenAI vision OCR fallback.")
    return steps


def parse_lawyer_query_with_gemini(user_text, language="en"):
    api_key = get_gemini_api_key()
    if not api_key:
        return parse_lawyer_query_with_fallback(user_text, language=language)

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        prompt = (
            "Extract lawyer-search filters from the following multilingual user query and return ONLY valid JSON with keys "
            "location and specialization. Convert location to common English city/place spelling when possible so it can match "
            "the database. Convert specialization to one of these exact values when possible: "
            f"{', '.join(LAWYER_SPECIALIZATIONS)}. Use empty strings if unknown.\n\n"
            f"User query: {user_text}"
        )
        response = client.models.generate_content(
            model=DEFAULT_GEMINI_MODEL,
            contents=prompt,
        )
        payload = json.loads(clean_json_text(getattr(response, "text", "") or ""))
        return {
            "location": ensure_text(payload.get("location")),
            "specialization": ensure_text(payload.get("specialization")),
            "raw_query": ensure_text(user_text),
            "source": "gemini",
        }
    except Exception:
        return parse_lawyer_query_with_fallback(user_text, language=language)


def search_lawyers(location="", specialization=""):
    location = normalize(location)
    specialization = normalize(specialization)
    lawyers = [lawyer_row_to_dict(row) for row in load_lawyer_data()]
    matches = []

    for lawyer in lawyers:
        lawyer_location = normalize(lawyer.get("location", ""))
        lawyer_address = normalize(lawyer.get("address", ""))
        lawyer_specialization = normalize(lawyer.get("specialization", ""))

        if location and location not in lawyer_location and location not in lawyer_address:
            continue
        if specialization and specialization not in lawyer_specialization:
            continue
        matches.append(lawyer)

    matches.sort(key=lambda item: (item.get("updated_at", ""), item.get("name", "")), reverse=True)
    return matches


def keyword_assessment(user_text):
    text = normalize(user_text)
    rules = [
        {
            "name": "Cheating or fraud",
            "match": ["cheat", "fraud", "deceive", "scam", "fake job", "took money", "ponzi", "forged promise"],
            "outcome": "Potentially criminal issue",
            "section_refs": ["IPC Section 415", "IPC Section 420", "BNS Section 318"],
            "penalties": "Cheating-related offences can involve imprisonment and fine depending on dishonest intention and loss caused.",
            "explanation": "The facts suggest deception, inducement, or dishonest gain.",
            "next_steps": [
                "Preserve payment proof, chats, emails, receipts, and bank details.",
                "Prepare a timeline showing what was promised and what actually happened.",
                "If money or property was taken by deception, a police complaint may be considered."
            ],
        },
        {
            "name": "Assault or hurt",
            "match": ["hit", "assault", "slap", "attack", "hurt", "beat", "violence", "injury", "punch"],
            "outcome": "Potentially criminal issue",
            "section_refs": ["IPC Section 319", "IPC Section 323", "IPC Section 351"],
            "penalties": "Use of force or causing hurt may lead to imprisonment, fine, or both depending on injury and weapon use.",
            "explanation": "The facts indicate physical force, assault, or bodily injury.",
            "next_steps": [
                "Seek medical examination if there was any injury.",
                "Keep photos, video, witness names, and treatment records.",
                "A complaint should clearly state date, place, and who was involved."
            ],
        },
        {
            "name": "Threat, intimidation, stalking, or harassment",
            "match": ["threat", "blackmail", "intimidate", "harass", "harassment", "stalk", "stalking", "abuse", "abusive calls"],
            "outcome": "Potentially criminal issue",
            "section_refs": ["IPC Section 503", "IPC Section 506", "Relevant harassment or stalking provisions"],
            "penalties": "Threat and intimidation offences can lead to imprisonment, fine, or both depending on severity and intent.",
            "explanation": "The issue appears to involve fear, coercion, repeated harassment, or threats.",
            "next_steps": [
                "Save call logs, messages, social media screenshots, and recordings where lawful.",
                "Note whether there was a threat to person, property, reputation, or family.",
                "Immediate police assistance may be appropriate where safety is at risk."
            ],
        },
        {
            "name": "Theft, robbery, or property loss",
            "match": ["stolen", "theft", "robbed", "robbery", "snatched", "took my phone", "took my bike", "stole"],
            "outcome": "Potentially criminal issue",
            "section_refs": ["IPC Section 378", "IPC Section 379", "IPC robbery provisions"],
            "penalties": "Property offences can attract imprisonment and fine depending on the manner of taking and use of force.",
            "explanation": "The facts suggest dishonest removal or taking of property.",
            "next_steps": [
                "Collect ownership proof like bill, registration, IMEI, or photographs.",
                "Record where and when the property was last seen.",
                "A police complaint usually needs item details and identifying information."
            ],
        },
        {
            "name": "Defamation",
            "match": ["defame", "false allegation", "reputation", "defamation", "false post", "false complaint"],
            "outcome": "Potentially criminal or civil issue",
            "section_refs": ["IPC Section 499", "IPC Section 500"],
            "penalties": "Defamation may lead to imprisonment up to 2 years, fine, or both, subject to legal exceptions and proof.",
            "explanation": "The facts may involve harmful imputation affecting reputation.",
            "next_steps": [
                "Preserve the exact statement, post, publication, or message.",
                "Check whether it was communicated to third parties.",
                "Legal advice is useful because truth, good faith, and statutory exceptions matter."
            ],
        },
        {
            "name": "Domestic violence or family abuse",
            "match": ["domestic violence", "husband beat", "wife beat", "dowry", "family abuse", "cruelty by husband", "in-laws"],
            "outcome": "Potentially criminal and protective-relief issue",
            "section_refs": ["IPC Section 498A", "Domestic Violence Act remedies"],
            "penalties": "Cruelty and related family violence issues may involve criminal action and separate protection or maintenance remedies.",
            "explanation": "The issue appears to concern abuse, cruelty, coercion, or violence within a domestic relationship.",
            "next_steps": [
                "Preserve messages, medical records, photos, and witness details.",
                "If there is immediate danger, contact police or emergency support immediately.",
                "You may also need advice on residence, protection, maintenance, and child-related remedies."
            ],
        },
        {
            "name": "Employment or salary dispute",
            "match": ["salary", "termination", "fired", "dismissed", "notice period", "employment", "wages", "company not paying"],
            "outcome": "Likely labour or civil issue",
            "section_refs": ["Employment contract terms", "Labour law remedies may apply"],
            "penalties": "This is often not a criminal issue by itself and may depend on contract terms, labour law, and workplace facts.",
            "explanation": "The issue appears related to wages, termination, notice, or service conditions.",
            "next_steps": [
                "Check your appointment letter, policy documents, salary slips, and emails.",
                "Identify whether the issue is unpaid wages, illegal termination, or notice pay.",
                "A labour-law or employment-law review may be more useful than criminal analysis."
            ],
        },
        {
            "name": "Property, rent, landlord, or tenancy",
            "match": ["landlord", "tenant", "rent", "evict", "eviction", "deposit", "property dispute", "flat owner"],
            "outcome": "Likely civil or tenancy issue",
            "section_refs": ["Tenancy agreement", "State rent and property laws may apply"],
            "penalties": "This may be a civil dispute unless there is force, cheating, trespass, or criminal intimidation.",
            "explanation": "The issue seems related to possession, rent, deposit, or terms of occupancy.",
            "next_steps": [
                "Keep the lease, payment proof, notice, and communication history.",
                "Check state-specific rent law and lock-in or notice clauses.",
                "Illegal force, threats, or dishonest conduct may change the legal analysis."
            ],
        },
        {
            "name": "Online abuse, cyber fraud, or privacy issue",
            "match": ["online fraud", "otp", "cyber", "hacked", "instagram", "whatsapp", "account hacked", "morphed", "private photo"],
            "outcome": "Potentially criminal issue",
            "section_refs": ["Relevant IPC/BNS provisions", "Applicable IT Act provisions may also be relevant"],
            "penalties": "Cyber issues can involve imprisonment, fine, account blocking, and digital evidence questions depending on the conduct.",
            "explanation": "The facts suggest digital misuse, impersonation, online fraud, or privacy-related harm.",
            "next_steps": [
                "Preserve screenshots, URLs, usernames, email headers, and transaction details.",
                "Change passwords and secure accounts immediately if compromise is ongoing.",
                "A cybercrime complaint may be appropriate depending on the facts."
            ],
        },
    ]

    matched = []
    for rule in rules:
        match_count = sum(1 for term in rule["match"] if term in text)
        if match_count:
            enriched_rule = dict(rule)
            enriched_rule["match_count"] = match_count
            matched.append(enriched_rule)

    if matched:
        matched.sort(key=lambda rule: (-rule["match_count"], -len(rule["match"]), rule["name"]))
        return matched[:3]

    return [
        {
            "name": "General legal review",
            "outcome": "Needs more facts",
            "section_refs": ["Exact provision depends on the detailed facts"],
            "penalties": "A reliable legal summary needs the exact act, intent, timing, place, and available evidence.",
            "explanation": "The current description is too broad to safely label as legal, illegal, civil, or criminal.",
            "next_steps": [
                "State what happened, who did it, when it happened, and what proof you have.",
                "Mention whether there was money loss, injury, threat, document signing, or police involvement.",
                "Include names of any notices, agreements, or official documents if relevant."
            ],
        }
    ]


def build_solution_steps(user_text, matched_rules):
    text = normalize(user_text)
    solution_steps = []

    if any(term in text for term in ["urgent", "immediate", "now", "today", "danger", "unsafe"]):
        solution_steps.append("If there is immediate danger, contact local police, emergency support, or a trusted lawyer without delay.")

    for rule in matched_rules:
        for step in rule["next_steps"]:
            if step not in solution_steps:
                solution_steps.append(step)

    if any(term in text for term in ["notice", "agreement", "contract", "offer letter", "lease"]):
        solution_steps.append("Review the exact wording of the notice or agreement before replying, because the legal position often depends on the written terms.")

    if any(term in text for term in ["money", "payment", "transfer", "bank", "upi", "salary"]):
        solution_steps.append("Keep transaction records in one place, including bank entries, UPI IDs, invoices, and screenshots.")

    if len(user_text.split()) < 12:
        solution_steps.append("Add more facts such as what happened, when it happened, who was involved, and what proof you already have.")

    return solution_steps[:5]


def format_fallback_answer(user_text, matched_rules, related_laws):
    dominant = matched_rules[0]
    extra_refs = []
    for law in related_laws[:5]:
        ref = f"{law.get('code', '')} {law.get('section', '')}".strip()
        if ref and ref not in extra_refs:
            extra_refs.append(ref)

    section_refs = []
    for rule in matched_rules:
        for ref in rule["section_refs"]:
            if ref not in section_refs:
                section_refs.append(ref)
    for ref in extra_refs:
        if ref not in section_refs:
            section_refs.append(ref)

    outcomes = ", ".join(dict.fromkeys(rule["outcome"] for rule in matched_rules))
    next_steps = build_solution_steps(user_text, matched_rules)
    issue_types = ", ".join(rule["name"] for rule in matched_rules)
    return (
        f"Preliminary view: {outcomes}\n\n"
        f"Possible issue type: {issue_types}\n\n"
        f"Why this may apply: {dominant['explanation']}\n\n"
        f"Relevant provisions to review: {', '.join(section_refs[:8])}\n\n"
        f"Possible legal consequence: {dominant['penalties']}\n\n"
        "What information would strengthen the analysis:\n"
        "- Exact actions taken by each person\n"
        "- Date, place, and sequence of events\n"
        "- Messages, documents, payments, medical records, or witness details\n\n"
        "Practical solution for this message:\n"
        + "\n".join(f"- {step}" for step in next_steps[:4])
        + "\n\nImportant: This is legal information, not formal legal advice or representation. For arrest risk, urgent threats, violence, or domestic abuse, contact a qualified advocate or local authorities immediately."
    )


def build_fallback_chat_response(user_text, target_language="en"):
    related_laws = search_laws(user_text, language=target_language)
    matched_rules = keyword_assessment(user_text)
    answer = format_fallback_answer(user_text, matched_rules, related_laws)

    return {
        "mode": "fallback",
        "answer": translate_text(answer, target_language),
        "matched_laws": translate_law_records(related_laws[:5], target_language),
    }


def build_ai_chat_prompt(user_text, related_laws, target_language="en"):
    context = "\n".join(
        f"{law['code']} {law['section']} - {law['title']}: {law['description']}"
        for law in related_laws[:5]
    )
    response_language = LANGUAGE_NAMES.get(target_language, "English")
    return (
        "You are an Indian legal information assistant. "
        "Answer the user's exact message, not a generic template. "
        "Be practical, cautious, and clear. "
        "State that you provide legal information, not formal representation. "
        "Do not invent certainty. If the facts are incomplete, say so. "
        "Use this structure exactly: "
        "1) Preliminary view, "
        "2) Possible issue type, "
        "3) Relevant provisions, "
        "4) Possible consequence, "
        "5) Missing facts, "
        "6) Practical solution for this message. "
        "The last section must give concrete action steps tailored to the user's facts. "
        "If the issue appears civil rather than criminal, say that plainly. "
        f"Respond in {response_language}. Preserve section numbers and statute names.\n\n"
        f"Known law context:\n{context or 'No local context found.'}\n\n"
        f"User scenario:\n{user_text}"
    )


def generate_openai_chat_response(user_text, related_laws, target_language="en"):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        input=build_ai_chat_prompt(user_text, related_laws, target_language),
    )
    return {
        "mode": "openai",
        "answer": (response.output_text or "").strip(),
        "matched_laws": translate_law_records(related_laws[:3], target_language),
    }


def generate_gemini_chat_response(user_text, related_laws, target_language="en"):
    api_key = get_gemini_api_key()
    if not api_key:
        return None

    from google import genai

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=DEFAULT_GEMINI_MODEL,
        contents=build_ai_chat_prompt(user_text, related_laws, target_language),
    )
    answer = ensure_text(getattr(response, "text", ""), "").strip()
    if not answer:
        raise ValueError("Gemini returned an empty response.")

    return {
        "mode": "gemini",
        "answer": answer,
        "matched_laws": translate_law_records(related_laws[:3], target_language),
    }


def maybe_generate_ai_response(user_text, language="en", prefer_gemini=False):
    target_language = resolve_output_language(user_text, normalize_language_code(language))
    related_laws = search_laws(user_text, language=target_language)

    if prefer_gemini or target_language in {"bn", "hi"}:
        try:
            gemini_response = generate_gemini_chat_response(user_text, related_laws, target_language)
            if gemini_response:
                return gemini_response
        except Exception:
            pass

    if not prefer_gemini:
        try:
            openai_response = generate_openai_chat_response(user_text, related_laws, target_language)
            if openai_response:
                return openai_response
        except Exception:
            pass

    if target_language == "en" and not prefer_gemini:
        try:
            gemini_response = generate_gemini_chat_response(user_text, related_laws, target_language)
            if gemini_response:
                return gemini_response
        except Exception:
            pass

    return build_fallback_chat_response(user_text, target_language)


def configure_tesseract():
    try:
        import pytesseract
    except Exception:
        return None

    configured = os.getenv("TESSERACT_CMD")
    candidates = [
        configured,
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            pytesseract.pytesseract.tesseract_cmd = candidate
            return candidate

    return None


def render_pdf_pages(pdf_path, max_pages=6):
    try:
        import fitz

        images = []
        with fitz.open(str(pdf_path)) as document:
            for page_index in range(min(len(document), max_pages)):
                page = document.load_page(page_index)
                pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                images.append(pixmap.tobytes("png"))
        if images:
            return images, "pymupdf"
    except Exception:
        pass

    try:
        from pdf2image import convert_from_path
        import io

        pil_images = convert_from_path(str(pdf_path), first_page=1, last_page=max_pages)
        images = []
        for image in pil_images:
            buffer = io.BytesIO()
            image.save(buffer, format="PNG")
            images.append(buffer.getvalue())
        if images:
            return images, "pdf2image"
    except Exception:
        pass

    return [], "none"


def extract_text_with_tesseract(image_bytes_list):
    configure_tesseract()

    try:
        import pytesseract
        from PIL import Image
        import io

        ocr_chunks = []
        for image_bytes in image_bytes_list:
            image = Image.open(io.BytesIO(image_bytes))
            text = pytesseract.image_to_string(image)
            if text.strip():
                ocr_chunks.append(text)
        return "\n".join(ocr_chunks).strip()
    except Exception:
        return ""


def extract_text_with_openai_vision(image_bytes_list):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return ""

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        content = [
            {
                "type": "input_text",
                "text": (
                    "Extract the readable text from these scanned legal document pages. "
                    "Return only the OCR text in reading order. Do not summarize."
                ),
            }
        ]
        for image_bytes in image_bytes_list[:5]:
            encoded = base64.b64encode(image_bytes).decode("ascii")
            content.append(
                {
                    "type": "input_image",
                    "image_url": f"data:image/png;base64,{encoded}",
                }
            )

        response = client.responses.create(
            model=os.getenv("OPENAI_VISION_MODEL", os.getenv("OPENAI_MODEL", "gpt-4.1-mini")),
            input=[{"role": "user", "content": content}],
        )
        return (response.output_text or "").strip()
    except Exception:
        return ""


def extract_text_from_pdf(pdf_path):
    extracted = ""
    issues = []

    try:
        from pypdf import PdfReader

        reader = PdfReader(str(pdf_path))
        pages = [page.extract_text() or "" for page in reader.pages]
        extracted = "\n".join(pages).strip()
    except Exception as exc:
        issues.append(f"Text extraction unavailable: {exc}")
        extracted = ""

    if extracted:
        return extracted, "text", issues

    image_bytes_list, render_engine = render_pdf_pages(pdf_path)
    if not image_bytes_list:
        issues.append("Image rendering unavailable: install PyMuPDF or configure pdf2image/Poppler.")
        return "", "none", issues

    extracted = extract_text_with_tesseract(image_bytes_list)
    if extracted:
        return extracted, f"ocr:{render_engine}:tesseract", issues

    issues.append(
        "Local OCR unavailable: install Tesseract OCR and optionally set TESSERACT_CMD if it is not on the default Windows path."
    )

    extracted = extract_text_with_openai_vision(image_bytes_list)
    if extracted:
        return extracted, f"ocr:{render_engine}:openai", issues

    if os.getenv("OPENAI_API_KEY"):
        issues.append("OpenAI vision OCR was attempted but did not return readable text.")
    else:
        issues.append("OpenAI vision OCR fallback skipped because OPENAI_API_KEY is not set.")

    return "", "none", issues


def detect_document_type(text):
    compact = re.sub(r"\s+", " ", text).strip()
    lower = compact.lower()

    document_rules = [
        {
            "label": "Rental Agreement / Lease Deed",
            "confidence": "high",
            "keywords": [
                "lease deed",
                "leave and license",
                "lessor",
                "lessee",
                "landlord",
                "tenant",
                "monthly rent",
                "security deposit",
                "demised premises",
            ],
        },
        {
            "label": "Employment Agreement / Offer Letter",
            "confidence": "high",
            "keywords": [
                "employment agreement",
                "offer letter",
                "employee",
                "employer",
                "probation",
                "ctc",
                "gross salary",
                "notice period",
                "joining date",
            ],
        },
        {
            "label": "Sale Deed / Property Transfer Document",
            "confidence": "high",
            "keywords": [
                "sale deed",
                "vendor",
                "purchaser",
                "schedule property",
                "consideration amount",
                "sub-registrar",
                "conveyance",
                "stamp duty",
            ],
        },
        {
            "label": "Affidavit",
            "confidence": "high",
            "keywords": [
                "affidavit",
                "solemnly affirm",
                "solemnly declare",
                "deponent",
                "verified at",
                "verification",
            ],
        },
        {
            "label": "Power of Attorney",
            "confidence": "high",
            "keywords": [
                "power of attorney",
                "attorney holder",
                "principal",
                "lawful attorney",
                "acts deeds and things",
            ],
        },
        {
            "label": "Court Order / Judgment",
            "confidence": "high",
            "keywords": [
                "in the court of",
                "petitioner",
                "respondent",
                "judgment",
                "order",
                "writ petition",
                "criminal appeal",
                "civil suit",
                "versus",
            ],
        },
        {
            "label": "Legal Notice",
            "confidence": "high",
            "keywords": [
                "legal notice",
                "under instructions from and on behalf of my client",
                "you are hereby called upon",
                "take notice",
                "failing which",
            ],
        },
        {
            "label": "Non-Disclosure Agreement (NDA)",
            "confidence": "high",
            "keywords": [
                "non-disclosure agreement",
                "nda",
                "confidential information",
                "receiving party",
                "disclosing party",
            ],
        },
        {
            "label": "Loan Agreement / Promissory Document",
            "confidence": "high",
            "keywords": [
                "loan agreement",
                "borrower",
                "lender",
                "repayment",
                "interest rate",
                "emi",
                "promissory note",
            ],
        },
        {
            "label": "Memorandum of Understanding (MoU)",
            "confidence": "high",
            "keywords": [
                "memorandum of understanding",
                "mou",
                "parties agree",
                "mutual understanding",
                "scope of collaboration",
            ],
        },
        {
            "label": "Partnership Deed",
            "confidence": "high",
            "keywords": [
                "partnership deed",
                "partners",
                "profit and loss",
                "partnership firm",
                "capital contribution",
            ],
        },
        {
            "label": "Will / Testament",
            "confidence": "high",
            "keywords": [
                "last will",
                "testament",
                "testator",
                "bequeath",
                "executor",
            ],
        },
        {
            "label": "General Contract / Agreement",
            "confidence": "medium",
            "keywords": [
                "this agreement is made on",
                "now therefore",
                "party of the first part",
                "party of the second part",
                "terms and conditions",
            ],
        },
    ]

    scored_matches = []
    for rule in document_rules:
        matched_keywords = [keyword for keyword in rule["keywords"] if keyword in lower]
        if matched_keywords:
            scored_matches.append(
                {
                    "label": rule["label"],
                    "confidence": rule["confidence"],
                    "score": len(matched_keywords),
                    "matched_keywords": matched_keywords[:5],
                }
            )

    if not scored_matches:
        return {
            "document_type": "Unclear legal document",
            "confidence": "low",
            "matched_keywords": [],
            "reason": "The PDF text was extracted, but there were not enough legal-document markers to classify it confidently.",
        }

    scored_matches.sort(key=lambda item: (-item["score"], item["label"]))
    best = scored_matches[0]
    return {
        "document_type": best["label"],
        "confidence": best["confidence"],
        "matched_keywords": best["matched_keywords"],
        "reason": (
            f"Detected phrases that commonly appear in {best['label'].lower()} documents."
        ),
    }


def simple_document_summary(text):
    compact = re.sub(r"\s+", " ", text).strip()
    preview = compact[:2400]
    sentences = re.split(r"(?<=[.!?])\s+", preview)
    bullets = sentences[:4]
    doc_type = detect_document_type(compact)

    obligations = []
    rights = []
    risks = []
    lower = compact.lower()

    if any(word in lower for word in ["shall", "must", "required", "obligated"]):
        obligations.append("The document contains mandatory duties or compliance language.")
    if any(word in lower for word in ["entitled", "right", "rights", "may receive"]):
        rights.append("The document appears to grant rights, benefits, or entitlements.")
    if any(word in lower for word in ["penalty", "termination", "liable", "breach", "fine"]):
        risks.append("The document mentions consequences for breach, liability, or penalties.")

    if not obligations:
        obligations.append("No obvious obligation keywords were detected in the extracted text.")
    if not rights:
        rights.append("No obvious rights-related keywords were detected in the extracted text.")
    if not risks:
        risks.append("No obvious risk keywords were detected in the extracted text.")

    return {
        "summary": " ".join(bullets) or "The PDF was read, but the extracted text is limited.",
        "obligations": obligations,
        "rights": rights,
        "risks": risks,
        "document_type": doc_type["document_type"],
        "document_confidence": doc_type["confidence"],
        "document_clues": doc_type["matched_keywords"],
        "document_reason": doc_type["reason"],
    }


def empty_document_summary(filename, extraction_issues):
    return {
        "summary": (
            f"{filename} was uploaded, but the app could not extract enough readable text to summarize it yet. "
            "This usually happens with scanned PDFs or image-only documents when OCR is not fully available."
        ),
        "obligations": ["No obligations could be extracted because readable document text was not available."],
        "rights": ["No rights or benefits could be extracted because readable document text was not available."],
        "risks": ["No risk clauses could be extracted because readable document text was not available."],
        "document_type": "Unclear legal document",
        "document_confidence": "low",
        "document_clues": [],
        "document_reason": (
            "The file uploaded successfully, but the extracted text was too limited for confident classification."
        ),
        "mode": "fallback",
        "extraction_issues": extraction_issues,
    }


def gemini_document_summary(pdf_path, filename):
    api_key = get_gemini_api_key()
    if not api_key:
        return None

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=DEFAULT_GEMINI_MODEL,
            contents=[
                types.Part.from_bytes(
                    data=pdf_path.read_bytes(),
                    mime_type="application/pdf",
                ),
                (
                    "Analyze this legal PDF and return ONLY valid JSON with these keys: "
                    "summary, obligations, rights, risks, document_type, document_confidence, "
                    "document_clues, document_reason, extracted_preview. "
                    "Rules: summary must be a short plain-language paragraph. obligations, rights, risks, "
                    "and document_clues must be arrays of short strings. document_confidence must be low, medium, or high. "
                    "If the document is unclear, say so cautiously. extracted_preview should be a short plain-text excerpt or empty string."
                ),
            ],
        )

        payload = json.loads(clean_json_text(getattr(response, "text", "") or ""))
        return {
            "summary": ensure_text(
                payload.get("summary"),
                "Gemini analyzed the PDF, but returned an incomplete summary.",
            ),
            "obligations": ensure_string_list(
                payload.get("obligations"),
                ["No obligations were clearly identified."],
            ),
            "rights": ensure_string_list(
                payload.get("rights"),
                ["No rights or benefits were clearly identified."],
            ),
            "risks": ensure_string_list(
                payload.get("risks"),
                ["No major legal risks were clearly identified."],
            ),
            "document_type": ensure_text(
                payload.get("document_type"),
                "Unclear legal document",
            ),
            "document_confidence": ensure_confidence(payload.get("document_confidence")),
            "document_clues": ensure_string_list(payload.get("document_clues"), []),
            "document_reason": ensure_text(
                payload.get("document_reason"),
                "Gemini reviewed the PDF directly, but the document type could not be classified confidently.",
            ),
            "extracted_preview": ensure_text(payload.get("extracted_preview"), ""),
            "mode": "gemini",
            "filename": filename,
            "extraction_mode": "gemini:pdf",
            "extraction_issues": [],
        }
    except Exception as exc:
        return {"error": f"Gemini PDF analysis failed: {exc}"}


def ai_document_summary(text):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        result = simple_document_summary(text)
        result["mode"] = "fallback"
        return result

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        doc_type = detect_document_type(text)
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            input=(
                "Read the following legal document text and produce a layman's summary with three sections: "
                "summary, obligations, rights, risks. Keep it simple and cautious. "
                f"The likely document type is: {doc_type['document_type']}.\n\n"
                f"{text[:12000]}"
            ),
        )
        raw = response.output_text
        return {
            "summary": raw,
            "obligations": [],
            "rights": [],
            "risks": [],
            "document_type": doc_type["document_type"],
            "document_confidence": doc_type["confidence"],
            "document_clues": doc_type["matched_keywords"],
            "document_reason": doc_type["reason"],
            "mode": "openai",
        }
    except Exception:
        result = simple_document_summary(text)
        result["mode"] = "fallback"
        return result


init_lawyer_db()


@app.context_processor
def inject_i18n_context():
    language = get_current_language()
    return {
        "active_language": language,
        "language_options": build_language_options(),
        "tr": lambda key: translate_ui(key, language),
    }


@app.route("/set-language")
def set_language():
    language = normalize_language_code(request.args.get("lang"))
    session["language"] = language
    return redirect(safe_next_path(request.args.get("next")))


@app.route("/")
def index():
    return render_template(
        "index.html",
        updated_at=datetime.now().strftime("%d %b %Y"),
        service_status=get_service_status(),
        lawyer_specializations=LAWYER_SPECIALIZATIONS,
        frontend_translations=UI_TRANSLATIONS,
    )


@app.route("/register", methods=["GET", "POST"])
@app.route("/lawyer-register", methods=["GET", "POST"])
def lawyer_register():
    form_values = {
        "name": "",
        "address": "",
        "phone": "",
        "specialization": "",
    }
    errors = []
    success_message = ""
    generated_lawyer_id = ""

    if request.method == "POST":
        form_values = {
            "name": ensure_text(request.form.get("name")),
            "address": ensure_text(request.form.get("address")),
            "phone": ensure_text(request.form.get("phone")),
            "specialization": ensure_text(request.form.get("specialization")),
        }
        password = ensure_text(request.form.get("password"))
        validated = validate_lawyer_form(request.form)
        errors = list(validated["errors"])

        if len(password) < 6:
            errors.append("Password must contain at least 6 characters.")

        if not errors:
            lawyer_id = generate_lawyer_id()
            timestamp = datetime.now().isoformat(timespec="seconds")
            lawyers = load_lawyer_data()
            lawyers.append(
                {
                    "lawyer_id": lawyer_id,
                    "name": validated["name"],
                    "address": validated["address"],
                    "phone": validated["phone"],
                    "location": validated["location"],
                    "specialization": validated["specialization"],
                    "password_hash": generate_password_hash(password),
                    "created_at": timestamp,
                    "updated_at": timestamp,
                }
            )
            save_lawyer_data(lawyers)

            success_message = translate_ui("register.success")
            generated_lawyer_id = lawyer_id
            form_values = {
                "name": "",
                "address": "",
                "phone": "",
                "specialization": "",
            }

    return render_template(
        "register.html",
        errors=errors,
        success_message=success_message,
        generated_lawyer_id=generated_lawyer_id,
        form_values=form_values,
        lawyer_specializations=LAWYER_SPECIALIZATIONS,
    )


@app.route("/login", methods=["GET", "POST"])
@app.route("/lawyer-login", methods=["GET", "POST"])
def lawyer_login():
    error = ""
    lawyer_id_value = ""

    if request.method == "POST":
        lawyer_id_value = ensure_text(request.form.get("lawyer_id")).upper()
        password = ensure_text(request.form.get("password"))
        lawyer = get_lawyer_by_id(lawyer_id_value)

        if not lawyer or not check_password_hash(lawyer["password_hash"], password):
            error = "Invalid Lawyer ID or password."
        else:
            session["lawyer_id"] = lawyer["lawyer_id"]
            return redirect(url_for("lawyer_dashboard"))

    return render_template("login.html", error=error, lawyer_id_value=lawyer_id_value)


@app.route("/dashboard", methods=["GET", "POST"])
@app.route("/lawyer-dashboard", methods=["GET", "POST"])
@login_required
def lawyer_dashboard():
    lawyer = get_lawyer_by_id(session["lawyer_id"])
    if not lawyer:
        session.pop("lawyer_id", None)
        return redirect(url_for("lawyer_login"))

    errors = []
    success_message = ""

    if request.method == "POST":
        action = ensure_text(request.form.get("action"))
        if action == "delete":
            lawyers = load_lawyer_data()
            lawyers = [
                record for record in lawyers if ensure_text(record.get("lawyer_id")) != lawyer["lawyer_id"]
            ]
            save_lawyer_data(lawyers)
            session.pop("lawyer_id", None)
            return redirect(url_for("lawyer_login", deleted="1"))

        validated = validate_lawyer_form(request.form)
        if validated["errors"]:
            errors = validated["errors"]
            lawyer = {
                **lawyer_row_to_dict(lawyer),
                "name": ensure_text(request.form.get("name")),
                "address": ensure_text(request.form.get("address")),
                "phone": ensure_text(request.form.get("phone")),
                "location": extract_location_from_address(request.form.get("address")),
                "specialization": ensure_text(request.form.get("specialization")),
            }
        else:
            timestamp = datetime.now().isoformat(timespec="seconds")
            lawyers = load_lawyer_data()
            for record in lawyers:
                if ensure_text(record.get("lawyer_id")) == session["lawyer_id"]:
                    record["name"] = validated["name"]
                    record["address"] = validated["address"]
                    record["phone"] = validated["phone"]
                    record["location"] = validated["location"]
                    record["specialization"] = validated["specialization"]
                    record["updated_at"] = timestamp
                    break
            save_lawyer_data(lawyers)
            lawyer = get_lawyer_by_id(session["lawyer_id"])
            success_message = translate_ui("dashboard.success")

    deleted_notice = request.args.get("deleted") == "1"
    return render_template(
        "dashboard.html",
        lawyer=lawyer_row_to_dict(lawyer),
        errors=errors,
        success_message=success_message,
        deleted_notice=deleted_notice,
        lawyer_specializations=LAWYER_SPECIALIZATIONS,
    )


@app.route("/logout")
@app.route("/lawyer-logout")
def lawyer_logout():
    session.pop("lawyer_id", None)
    return redirect(url_for("lawyer_login"))


# ============================================
# USER AUTHENTICATION ROUTES (NEW)
# ============================================

@app.route("/user-register", methods=["GET", "POST"])
def user_register():
    form_values = {
        "email": "",
        "full_name": "",
        "phone": "",
    }
    errors = []
    success_message = ""
    generated_user_id = ""

    if request.method == "POST":
        form_values = {
            "email": ensure_text(request.form.get("email")).strip().lower(),
            "full_name": ensure_text(request.form.get("full_name")).strip(),
            "phone": ensure_text(request.form.get("phone")).strip(),
        }
        password = ensure_text(request.form.get("password")).strip()

        validated = validate_user_form(request.form)
        errors = list(validated["errors"])

        if not errors:
            user_id = generate_user_id()
            timestamp = datetime.now().isoformat(timespec="seconds")
            users = load_user_data()
            users.append(
                {
                    "user_id": user_id,
                    "email": validated["email"],
                    "full_name": validated["full_name"],
                    "phone": validated["phone"],
                    "password_hash": generate_password_hash(password),
                    "created_at": timestamp,
                    "updated_at": timestamp,
                }
            )
            save_user_data(users)

            success_message = "Registration successful! Your User ID is: " + user_id
            generated_user_id = user_id
            form_values = {
                "email": "",
                "full_name": "",
                "phone": "",
            }

    return render_template(
        "user-register.html",
        errors=errors,
        success_message=success_message,
        generated_user_id=generated_user_id,
        form_values=form_values,
    )


@app.route("/user-login", methods=["GET", "POST"])
def user_login():
    error = ""
    email_value = ""

    if request.method == "POST":
        email_value = ensure_text(request.form.get("email")).lower().strip()
        password = ensure_text(request.form.get("password"))
        user = get_user_by_email(email_value)

        if not user or not check_password_hash(user["password_hash"], password):
            error = "Invalid email or password."
        else:
            session["user_id"] = user["user_id"]
            return redirect(url_for("user_dashboard"))

    return render_template("user-login.html", error=error, email_value=email_value)


@app.route("/user-dashboard", methods=["GET", "POST"])
@login_required(user_type="user")
def user_dashboard():
    user = get_user_by_id(session["user_id"])
    if not user:
        session.pop("user_id", None)
        return redirect(url_for("user_login"))

    errors = []
    success_message = ""
    user_documents = get_user_documents(user["user_id"])

    if request.method == "POST":
        action = ensure_text(request.form.get("action"))
        if action == "delete":
            users = load_user_data()
            users = [
                record for record in users if ensure_text(record.get("user_id")) != user["user_id"]
            ]
            save_user_data(users)
            session.pop("user_id", None)
            return redirect(url_for("user_login"))

        if action == "update":
            full_name = ensure_text(request.form.get("full_name")).strip()
            phone = ensure_text(request.form.get("phone")).strip()

            if len(full_name) < 2:
                errors.append("Full name must contain at least 2 characters.")

            if not errors:
                users = load_user_data()
                for record in users:
                    if record.get("user_id") == user["user_id"]:
                        record["full_name"] = full_name
                        record["phone"] = phone
                        record["updated_at"] = datetime.now().isoformat(timespec="seconds")
                save_user_data(users)
                user = get_user_by_id(user["user_id"])  # Reload user data
                success_message = "Profile updated successfully."

    return render_template(
        "user-dashboard.html",
        user=user,
        errors=errors,
        success_message=success_message,
        user_documents=user_documents,
    )


@app.route("/user-logout")
def user_logout():
    session.pop("user_id", None)
    return redirect(url_for("index"))


# ============================================
# DOCUMENT MANAGEMENT ROUTES (NEW)
# ============================================

@app.route("/drafts/new", methods=["GET"])
@login_required(user_type="user")
def select_template():
    """Show template selection page"""
    return render_template(
        "select-template.html",
        templates=DOCUMENT_TEMPLATES.values(),
    )


@app.route("/api/draft/create", methods=["POST"])
@login_required(user_type="user")
def create_draft():
    """Create a new blank draft from selected template"""
    template_type = ensure_text(request.form.get("template_type")).strip()

    if template_type not in DOCUMENT_TEMPLATES:
        return jsonify({"error": "Invalid template type"}), 400

    doc_id = generate_document_id()
    timestamp = datetime.now().isoformat(timespec="seconds")
    documents = load_user_documents()

    documents.append(
        {
            "doc_id": doc_id,
            "user_id": session["user_id"],
            "template_type": template_type,
            "title": f"New {DOCUMENT_TEMPLATES[template_type]['name']}",
            "document_content": "",
            "form_data": {},
            "status": "draft",
            "created_at": timestamp,
            "updated_at": timestamp,
            "last_accessed": timestamp,
        }
    )
    save_user_documents(documents)

    return jsonify({"doc_id": doc_id, "redirect": f"/draft/{doc_id}"})


@app.route("/draft/<doc_id>", methods=["GET"])
@login_required(user_type="user")
def edit_draft(doc_id):
    """Show draft editor"""
    doc = get_document_by_id(doc_id)

    if not doc or doc.get("user_id") != session["user_id"]:
        return redirect(url_for("user_dashboard"))

    template_type = doc.get("template_type")
    if template_type not in DOCUMENT_TEMPLATES:
        return redirect(url_for("user_dashboard"))

    template = DOCUMENT_TEMPLATES[template_type]

    return render_template(
        "draft-editor.html",
        doc=doc,
        template=template,
    )


@app.route("/api/draft/<doc_id>", methods=["GET", "PUT", "DELETE"])
@login_required(user_type="user")
def manage_draft(doc_id):
    """Get, update, or delete a draft"""
    doc = get_document_by_id(doc_id)

    if not doc or doc.get("user_id") != session["user_id"]:
        return jsonify({"error": "Document not found or access denied"}), 404

    if request.method == "GET":
        return jsonify(doc)

    if request.method == "PUT":
        title = ensure_text(request.form.get("title", "")).strip() or doc.get("title")
        content = ensure_text(request.form.get("content", "")).strip()
        form_data = request.form.to_dict()

        documents = load_user_documents()
        for document in documents:
            if document.get("doc_id") == doc_id:
                document["title"] = title
                document["document_content"] = content
                document["form_data"] = form_data
                document["updated_at"] = datetime.now().isoformat(timespec="seconds")
                document["last_accessed"] = datetime.now().isoformat(timespec="seconds")
        save_user_documents(documents)

        return jsonify({"success": True, "message": "Draft updated successfully"})

    if request.method == "DELETE":
        documents = load_user_documents()
        documents = [d for d in documents if d.get("doc_id") != doc_id]
        save_user_documents(documents)

        return jsonify({"success": True, "message": "Draft deleted successfully"})


@app.route("/api/draft/<doc_id>/download", methods=["GET"])
@login_required(user_type="user")
def download_draft(doc_id):
    """Download draft as text file"""
    doc = get_document_by_id(doc_id)

    if not doc or doc.get("user_id") != session["user_id"]:
        return jsonify({"error": "Document not found or access denied"}), 404

    content = doc.get("document_content", "")
    title = doc.get("title", "document")
    filename = f"{title.replace(' ', '_').lower()}.txt"

    return content, 200, {
        "Content-Type": "text/plain; charset=utf-8",
        "Content-Disposition": f'attachment; filename="{filename}"',
    }


@app.route("/api/draft/generate", methods=["POST"])
@login_required(user_type="user")
def generate_draft_content():
    """Generate document content using Gemini API"""
    template_type = ensure_text(request.form.get("template_type")).strip()

    if template_type not in DOCUMENT_TEMPLATES:
        return jsonify({"error": "Invalid template type"}), 400

    # Prepare form data for Gemini
    template = DOCUMENT_TEMPLATES[template_type]
    form_data = {}
    for field in template["fields"]:
        form_data[field["name"]] = ensure_text(request.form.get(field["name"], "")).strip()

    # Call Gemini to generate content
    generated_content, error = generate_document_with_gemini(template_type, form_data)

    if error:
        return jsonify({"error": error, "success": False}), 400

    return jsonify({
        "success": True,
        "content": generated_content,
        "message": "Document generated successfully with AI assistance."
    })


@app.errorhandler(RequestEntityTooLarge)
def handle_large_upload(_exc):
    return (
        jsonify({"error": f"PDF is too large. Upload a file up to {MAX_UPLOAD_SIZE_MB} MB."}),
        413,
    )


@app.route("/api/search")
def api_search():
    query = request.args.get("query", "")
    language = normalize_language_code(request.args.get("lang"))
    results = search_laws(query, language=language)
    if language != "en":
        results = translate_law_records(results, language)
    return jsonify({"results": results, "count": len(results)})


@app.route("/api/lawyer-search")
def api_lawyer_search():
    query = ensure_text(request.args.get("query"))
    language = normalize_language_code(request.args.get("lang"))
    if not query:
        return jsonify({"error": "Please enter a lawyer search query."}), 400

    parsed_query = parse_lawyer_query_with_gemini(query, language=language)
    lawyers = search_lawyers(
        location=parsed_query.get("location", ""),
        specialization=parsed_query.get("specialization", ""),
    )
    return jsonify(
        {
            "query": query,
            "parsed": parsed_query,
            "results": lawyers,
            "count": len(lawyers),
        }
    )


@app.route("/api/chat", methods=["POST"])
def api_chat():
    payload = request.get_json(silent=True) or {}
    message = (payload.get("message") or "").strip()
    language = normalize_language_code(payload.get("language") or "")
    prefer_gemini = bool(payload.get("prefer_gemini"))
    if not message:
        return jsonify({"error": "Please enter your legal question."}), 400
    return jsonify(maybe_generate_ai_response(message, language, prefer_gemini=prefer_gemini))


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    language = normalize_language_code(request.form.get("language") or request.args.get("lang"))
    if "file" not in request.files:
        return jsonify({"error": "Please upload a PDF file."}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "Please choose a PDF file first."}), 400

    if not file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files are supported."}), 400

    filename = secure_filename(file.filename)
    pdf_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf", dir=app.config["UPLOAD_FOLDER"]) as tmp:
            file.save(tmp.name)
            pdf_path = Path(tmp.name)

        gemini_result = gemini_document_summary(pdf_path, filename)
        if gemini_result and not gemini_result.get("error"):
            gemini_result = translate_document_result(gemini_result, language)
            gemini_result["service_status"] = get_service_status()
            return jsonify(gemini_result)

        text, extraction_mode, extraction_issues = extract_text_from_pdf(pdf_path)
        if gemini_result and gemini_result.get("error"):
            extraction_issues = [gemini_result["error"], *extraction_issues]

        if not text.strip():
            analysis = empty_document_summary(filename, extraction_issues)
            analysis["filename"] = filename
            analysis["extraction_mode"] = extraction_mode
            analysis["extracted_preview"] = "No readable text could be extracted from this PDF."
            analysis["resolution_steps"] = get_pdf_resolution_steps()
            analysis = translate_document_result(analysis, language)
            analysis["service_status"] = get_service_status()
            return jsonify(analysis)

        analysis = ai_document_summary(text)
        analysis["filename"] = filename
        analysis["extraction_mode"] = extraction_mode
        analysis["extracted_preview"] = text[:1500]
        analysis["extraction_issues"] = extraction_issues
        analysis = translate_document_result(analysis, language)
        analysis["service_status"] = get_service_status()
        return jsonify(analysis)
    except RequestEntityTooLarge:
        raise
    except Exception as exc:
        return (
            jsonify(
                {
                    "error": "The PDF upload reached the server, but processing failed.",
                    "details": [str(exc)],
                    "service_status": get_service_status(),
                    "resolution_steps": get_pdf_resolution_steps(),
                }
            ),
            500,
        )
    finally:
        try:
            if pdf_path:
                pdf_path.unlink(missing_ok=True)
        except Exception:
            pass


if __name__ == "__main__":
    app.run(debug=True)
