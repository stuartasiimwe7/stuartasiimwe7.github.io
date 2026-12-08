"""Check production routes and the contact rejection path without sending mail."""

import os
import struct
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

BASE = "https://www.stuartasiimwe.com"
STAMP = os.environ.get("GITHUB_RUN_ID", "manual")
ASSETS = Path(__file__).resolve().parents[1] / "domain"


def fetch(path):
    with urlopen(Request(f"{BASE}{path}?deploy={STAMP}", headers={"User-Agent": "curl/8.0"}), timeout=20) as response:
        if response.status != 200 or urlsplit(response.url).path != path:
            raise RuntimeError(f"Unexpected response for {path}: {response.url}")
        if "noindex" in response.headers.get("X-Robots-Tag", "").lower():
            raise RuntimeError(f"Production URL unexpectedly has noindex: {path}")
        return response.read()


sitemap = ET.fromstring(fetch("/sitemap.xml"))
urls = {entry.text for entry in sitemap.findall(".//{*}loc")}
if not {BASE + "/", BASE + "/contact.html"} <= urls:
    raise RuntimeError("Sitemap is missing the homepage or contact page")
for url in sorted(urls):
    if not url.startswith(BASE + "/"):
        raise RuntimeError(f"Unexpected sitemap host: {url}")
    path = urlsplit(url).path
    html = fetch(path)
    if b'href="/favicon.png"' not in html:
        raise RuntimeError(f"Page is missing the shared favicon: {path}")
    if path == "/":
        description = (
            b"Stuart Asiimwe is a software engineer and applied AI researcher "
            b"working across DevOps, computer vision, and AI-based cybersecurity."
        )
        if description not in html or b"Built as a living workshop" in html:
            raise RuntimeError("Homepage search description is outdated")
    if path == "/contact.html":
        for marker in (b'action="/api/contact"', b'mailto:dev@stuartasiimwe.com', b'cf-turnstile'):
            if marker not in html:
                raise RuntimeError(f"Contact page is missing {marker!r}")
    print(f"Page OK: {path}")

for path, size in (("/favicon.png", 96), ("/apple-touch-icon.png", 180)):
    data = fetch(path)
    if not data.startswith(b"\x89PNG\r\n\x1a\n") or struct.unpack(">II", data[16:24]) != (size, size):
        raise RuntimeError(f"Expected a square {size}px PNG at {path}")
    print(f"Icon OK: {path}")
if not fetch("/favicon.ico").startswith(b"\x00\x00\x01\x00"):
    raise RuntimeError("Expected an ICO at /favicon.ico")
if b"<svg" not in fetch("/favicon.svg"):
    raise RuntimeError("Expected an SVG at /favicon.svg")

for pdf in sorted(ASSETS.glob("assets/papers/*.pdf")):
    path = "/" + pdf.relative_to(ASSETS).as_posix()
    if not fetch(path).startswith(b"%PDF-"):
        raise RuntimeError(f"Expected a PDF at {path}")
    print(f"PDF OK: {path}")

request = Request(
    BASE + "/api/contact",
    data=urlencode({
        "name": "Deployment check",
        "email": "check@example.com",
        "subject": "Invalid Turnstile token check",
        "message": "This submission should be rejected.",
        "cf-turnstile-response": "invalid-deployment-check-token",
    }).encode(),
    headers={"Origin": BASE, "User-Agent": "curl/8.0"},
)
try:
    with urlopen(request, timeout=20):
        raise RuntimeError("Contact endpoint accepted an invalid token")
except HTTPError as error:
    if error.code != 403 or not error.read().startswith(b"Verification failed."):
        raise
    print("Invalid Turnstile token rejected")
