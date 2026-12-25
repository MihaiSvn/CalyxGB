REGION_CODES = {
    "USA": "US",
    "Europe": "EU",
    "Japan": "JP",
    "World": "WW",
    "UK": "UK",
    "France": "FR",
    "Germany": "DE",
    "Spain": "ES",
    "Italy": "IT",
}

def format_region(raw: str | None) -> str:
    if not raw or raw.strip().upper() == "N/A":
        return "N/A"
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    codes = [REGION_CODES.get(p, p[:2].upper()) for p in parts]
    return ", ".join(codes)  # ex: "US, EU"