import re

def clean_name(name: str):
    # Remove extra spaces
    name = " ".join(name.split()).lower()

    # Remove unwanted characters (keep letters, numbers, spaces)
    name = re.sub(r'[^a-z0-9 ]+', '', name)

    # Validate non-empty
    if not name.strip():
        raise ValueError("Category cannot be empty.")

    # Validate length
    if len(name) < 3:
        raise ValueError("Category must be at least 3 characters.")

    return name