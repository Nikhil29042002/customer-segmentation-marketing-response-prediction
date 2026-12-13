import hashlib
import logging
from pathlib import Path

import requests

from prepare import DIGEST, RAW, SOURCE, prepare

URL = "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip"


def obtain() -> Path:
    """Use the supplied archive first. Network is only for new checkouts."""
    if SOURCE.exists():
        return prepare()
    try:
        response = requests.get(URL, timeout=(10, 60))
        response.raise_for_status()
        if hashlib.sha256(response.content).hexdigest() != DIGEST:
            raise ValueError("Unexpected archive checksum")
        with SOURCE.open("xb") as f:
            f.write(response.content)
    except (requests.RequestException, OSError, ValueError) as e:
        logging.warning("Place bank+marketing.zip from %s in project root. %s", URL, e)
        if (RAW / "bank-full.csv").is_file():
            return RAW / "bank-full.csv"
        raise
    return prepare()


if __name__ == "__main__":
    obtain()
