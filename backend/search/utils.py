import urllib.parse

def normalize_url(url: str) -> str:
    """
    Normalize a URL by removing fragment identifiers and stripping trailing slashes.
    """
    if not url:
        return url

    # Remove fragment
    url = urllib.parse.urldefrag(url)[0]

    # Strip trailing slash
    return url.rstrip('/')
