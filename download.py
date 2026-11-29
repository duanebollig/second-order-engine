from dataclasses import dataclass
import hashlib
from pathlib import Path
import requests

from config import DATA_DIR, REQUEST_TIMEOUT, LASTUPDATE_URL


@dataclass(frozen=True)
class GdeltLink:
    size_bytes: int
    md5: str
    url: str


@dataclass(frozen=True)
class GdeltBatch:
    export: GdeltLink
    mentions: GdeltLink
    gkg: GdeltLink


class DownloadIntegrityError(Exception):
    """Downloaded file doesn't match GDELT's listed size or MD5."""


def get_latest_batch(
    url: str = LASTUPDATE_URL,
) -> list[GdeltLink]:
    response = requests.get(url, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    lines = response.text.splitlines()
    batch = []
    for size, md5, link_url in (line.split() for line in lines):
        fixed_redirect_link = link_url.replace("http://", "https://") # GDELT redirect is broken
        batch.append(GdeltLink(int(size), md5, fixed_redirect_link))
    return batch


def download_gdelt_link(
    link: GdeltLink,
) -> Path:
    response = requests.get(link.url, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    if len(response.content) != link.size_bytes:
        raise DownloadIntegrityError("Downloaded file byte size does not match expected size.")
    if hashlib.md5(response.content).hexdigest() != link.md5:
        raise DownloadIntegrityError("Downloaded MD5 hash does not match expected hash.")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    file_to_download = link.url.split("/")[-1]
    download_path = DATA_DIR / file_to_download
    download_path.write_bytes(response.content)
    return download_path
    

if __name__ == "__main__":
    batch = get_latest_batch()
    download_gdelt_link(batch[0])