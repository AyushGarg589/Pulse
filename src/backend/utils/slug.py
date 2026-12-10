from slugify import slugify
import secrets

def generate_unique_slug(title : str): 
    base_slug = slugify(title)
    random_suffix = secrets.token_hex(4)
    return f"{base_slug}-{random_suffix}"


def generate_category_slug(title : str):
    return slugify(title)