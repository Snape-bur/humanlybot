import re

def humanize(text: str) -> str:
    text = text.strip()

    text = re.sub(r"\bAI\b", "I", text)
    text = re.sub(r"\butilize\b", "use", text, flags=re.I)
    text = re.sub(r"\btherefore\b", "so", text, flags=re.I)
    text = re.sub(r"\bhowever\b", "but", text, flags=re.I)

    if not text.endswith((".", "!", "?")):
        text += "."

    return text
