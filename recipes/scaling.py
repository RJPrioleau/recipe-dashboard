import re
from fractions import Fraction
from unicodedata import normalize


_VULGAR_FRACTIONS = "¼½¾⅐⅑⅒⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞"
_FRACTION_TRANSLATION = str.maketrans({
    character: " " + normalize("NFKC", character).replace("⁄", "/")
    for character in _VULGAR_FRACTIONS
})
_AMOUNT = (
    rf"(?:[0-9]+[ \t]*)?[{_VULGAR_FRACTIONS}]"
    r"|(?:[0-9]+[ \t]+)?[0-9]+[/⁄][0-9]+"
    r"|[0-9]+(?:\.[0-9]+)?|\.[0-9]+"
)
_UNIT = (
    r"(?:cups?|tablespoons?|tbsp|teaspoons?|tsp|"
    r"fluid[ \t]+ounces?|fl[ \t]+oz|ounces?|oz|pounds?|lbs?|"
    r"grams?|g|kilograms?|kg|millilit(?:er|re)s?|ml|lit(?:er|re)s?|l)"
)
_LEADING_MEASUREMENT = re.compile(
    rf"(?P<prefix>[ \t]*(?:[-*•][ \t]+)?)(?P<amount>{_AMOUNT})[ \t]*(?P<unit>{_UNIT})\.?(?=[ \t]+\S)",
    re.IGNORECASE,
)
_ADDITIONAL_MEASUREMENT = re.compile(rf"(?<![\w./⁄])(?:{_AMOUNT})[ \t]*{_UNIT}\b", re.IGNORECASE)
_QUALIFIER = re.compile(r"\b(?:to taste|as needed|or more|or less|plus|minus)\b", re.IGNORECASE)


def half_batch_ingredients(ingredients):
    return "".join(_halve_line(line) for line in ingredients.splitlines(keepends=True))


def _halve_line(line):
    match = _LEADING_MEASUREMENT.match(line)
    if not match or _QUALIFIER.search(line) or _ADDITIONAL_MEASUREMENT.search(line, match.end()):
        return line

    parts = match["amount"].translate(_FRACTION_TRANSLATION).replace("⁄", "/").split()
    try:
        amount = sum(Fraction(part) for part in parts) / 2
    except (ValueError, ZeroDivisionError):
        return line

    whole, numerator = divmod(amount.numerator, amount.denominator)
    if whole and numerator:
        scaled = f"{whole} {numerator}/{amount.denominator}"
    else:
        scaled = str(amount)
    suffix = line[match.end("amount"):]
    if amount == 1 and match["unit"].lower().endswith("s"):
        plural_end = match.end("unit")
        suffix = line[match.end("amount"):plural_end - 1] + line[plural_end:]
    return f"{match['prefix']}{scaled}{suffix}"
