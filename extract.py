import re
from datetime import datetime
from decimal import Decimal

LABELS = {
    "amounts": "Суммы",
    "dates": "Даты",
    "phones": "Телефоны",
    "emails": "Email",
    "inns": "ИНН",
}

EMAIL = re.compile(r"(?<![\w.+-])[a-z0-9._%+-]+@[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,}(?![\w-])", re.I)
EMAIL_MISSING_DOT = re.compile(
    r"(?<![\w.+-])([a-z0-9._%+-]+@[a-z0-9-]+(?:\.[a-z0-9-]+)*)"
    r"[ \t]+(com|org|net|ru|io|edu|gov)(?![\w.-])", re.I
)
DATE = re.compile(r"(?<!\d)(?:\d{4}-\d{2}-\d{2}|\d{1,2}[./-]\d{1,2}[./-]\d{4})(?!\d)")
PHONE = re.compile(
    r"(?<![\w+])(?:\+7|8)[ -]?(?:\(\d{3}\)|\d{3})[ -]?\d{3}[ -]?\d{2}[ -]?\d{2}(?!\w)"
    r"|(?<![\w+])\+[1-9](?:[ ()-]?\d){7,14}(?![ ()-]?\d)"
)
INN = re.compile(r"\b(?:ИНН|INN)\s*[:№#]?\s*(\d{12}|\d{10})(?!\d)", re.I)
NUMBER = r"(?:\d{1,3}(?:[ .,\u00a0\u202f]\d{3})+|\d+)(?:[.,]\d{1,2})?"
CURRENCY = r"₽|€|\$|руб(?:\.|лей)?|RUB|USD|EUR"
AMOUNT = re.compile(
    rf"(?<![\w.,])(?:(?P<number>{NUMBER})[^\S\n]*(?P<currency>{CURRENCY})(?!\w)"
    rf"|(?P<symbol>[€$₽])\s*(?P<after>{NUMBER})(?![\w.,]|[ \u00a0\u202f]+\d))", re.I
)
CURRENCIES = {"₽": "RUB", "$": "USD", "€": "EUR"}


def normalize_amount(number, currency):
    number = re.sub(r"\s+", "", number)
    decimal = re.search(r"[.,](\d{1,2})$", number)
    if decimal:
        whole = re.sub(r"[.,]", "", number[:decimal.start()])
        number = whole + "." + decimal.group(1)
    else:
        number = re.sub(r"[.,]", "", number)
    currency = currency.upper()
    if currency.startswith("РУБ"):
        currency = "RUB"
    return f"{Decimal(number):.2f} {CURRENCIES.get(currency, currency)}"


def normalize_date(value):
    for pattern in ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(value, pattern).date().isoformat()
        except ValueError:
            continue
    return None


def normalize_phone(value):
    digits = re.sub(r"\D", "", value)
    if not value.startswith("+") and len(digits) == 11:
        digits = "7" + digits[1:]
    return "+" + digits


def extract_entities(text):
    """Return unique, normalized values in their order of appearance."""
    amounts = [
        normalize_amount(match["number"] or match["after"], match["currency"] or match["symbol"])
        for match in AMOUNT.finditer(text)
    ]
    email_text = EMAIL_MISSING_DOT.sub(r"\1.\2", text)
    values = {
        "amounts": amounts,
        "dates": [normalize_date(match[0]) for match in DATE.finditer(text)],
        "phones": [normalize_phone(match[0]) for match in PHONE.finditer(text)],
        "emails": [match[0] for match in EMAIL.finditer(email_text)],
        "inns": [match[1] for match in INN.finditer(text)],
    }
    return {key: list(dict.fromkeys(value for value in items if value)) for key, items in values.items()}
