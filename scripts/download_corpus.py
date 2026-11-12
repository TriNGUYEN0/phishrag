"""Re-download the whole corpus from sources.json (reproducibility).

Usage:
    python scripts/download_corpus.py                  # download missing files into the project
    python scripts/download_corpus.py --dest /tmp/copy # rebuild a full copy elsewhere and compare sha256
    python scripts/download_corpus.py --force          # re-download even if the file exists
    python scripts/download_corpus.py --update-metadata  # write sha256 / size / date into sources.json

Design choices (see docs/CHOIX.md):
    - sources.json is the single source of truth: this script reads only it.
    - Politeness: explicit User-Agent, 1 s pause between requests, robots.txt
      checked before every request (urllib.robotparser, standard library).
    - Some original files are only published inside a big archive (Éduscol zip,
      672 MB). Instead of downloading the whole archive, we read its central
      directory and the single member we need with HTTP Range requests:
      Python's zipfile only needs a seekable file object, which HttpRangeFile
      provides.
    - After downloading, the sha256 is compared with the recorded one. Static
      files (PDF, TXT, DOCX) must match exactly; living HTML pages may change,
      so a mismatch there is only a warning.
"""
from __future__ import annotations

import argparse
import io
import json
import sys
import time
import unicodedata
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib import robotparser
from urllib.parse import urlsplit

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from phishrag.config import get_config, path  # noqa: E402
from phishrag.corpus import sha256_file  # noqa: E402

CFG = get_config()["download"]
HEADERS = {"User-Agent": CFG["user_agent"]}
_last_request = 0.0
_robots: dict[str, robotparser.RobotFileParser] = {}


# --------------------------------------------------------------------------- #
# Politeness helpers
# --------------------------------------------------------------------------- #
def polite_pause() -> None:
    """Wait so that two requests are at least `delay_seconds` apart."""
    global _last_request
    wait = CFG["delay_seconds"] - (time.monotonic() - _last_request)
    if wait > 0:
        time.sleep(wait)
    _last_request = time.monotonic()


def allowed_by_robots(url: str) -> bool:
    """Check robots.txt of the host (fetched once per host, then cached)."""
    parts = urlsplit(url)
    base = f"{parts.scheme}://{parts.netloc}"
    if base not in _robots:
        rp = robotparser.RobotFileParser()
        polite_pause()
        try:
            resp = requests.get(base + "/robots.txt", headers=HEADERS, timeout=30)
            # No robots.txt (404) means everything is allowed.
            rp.parse(resp.text.splitlines() if resp.status_code == 200 else [])
        except requests.RequestException:
            rp.parse([])
        _robots[base] = rp
    return _robots[base].can_fetch(HEADERS["User-Agent"], url)


def http_get(url: str, attempts: int = 3, **kwargs) -> requests.Response:
    """GET with politeness and a few retries.

    Public servers sometimes cut a transfer in the middle (IncompleteRead) or
    answer 5xx under load: we retry with an increasing pause instead of failing
    the whole reproduction. 4xx errors (403, 404) are not retried.
    """
    headers = {**HEADERS, **kwargs.pop("headers", {})}
    for attempt in range(1, attempts + 1):
        polite_pause()
        try:
            resp = requests.get(url, headers=headers, timeout=CFG["timeout_seconds"], **kwargs)
            if resp.status_code >= 500 and attempt < attempts:
                raise requests.ConnectionError(f"HTTP {resp.status_code}")
            resp.raise_for_status()
            return resp
        except (requests.ConnectionError, requests.Timeout, requests.exceptions.ChunkedEncodingError) as exc:
            if attempt == attempts:
                raise
            print(f"    nouvel essai dans {5 * attempt} s ({type(exc).__name__})")
            time.sleep(5 * attempt)
    raise RuntimeError("unreachable")


# --------------------------------------------------------------------------- #
# Extraction of one member of a remote zip, without downloading the archive
# --------------------------------------------------------------------------- #
class HttpRangeFile(io.RawIOBase):
    """Minimal read-only, seekable file backed by HTTP Range requests."""

    def __init__(self, url: str):
        self.url, self.pos = url, 0
        polite_pause()
        head = requests.head(url, headers=HEADERS, timeout=CFG["timeout_seconds"], allow_redirects=True)
        head.raise_for_status()
        self.size = int(head.headers["Content-Length"])

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.pos

    def seek(self, offset: int, whence: int = 0) -> int:
        self.pos = {0: offset, 1: self.pos + offset, 2: self.size + offset}[whence]
        return self.pos

    def read(self, n: int = -1) -> bytes:
        if n is None or n < 0:
            n = self.size - self.pos
        if n == 0 or self.pos >= self.size:
            return b""
        end = min(self.pos + n, self.size) - 1
        resp = http_get(self.url, headers={"Range": f"bytes={self.pos}-{end}"})
        if resp.status_code != 206:
            raise IOError("Le serveur ne gère pas les requêtes Range")
        self.pos += len(resp.content)
        return resp.content


def _member_name(info: zipfile.ZipInfo) -> str:
    """Readable member name.

    Archives made on macOS store UTF-8 names without the UTF-8 flag, so Python
    decodes them as cp437 ("Cyberse╠ücurite"). We re-decode them and normalise
    accents (NFC) so that sources.json can contain readable names.
    """
    name = info.filename
    if not info.flag_bits & 0x800:
        try:
            name = name.encode("cp437").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
    return unicodedata.normalize("NFC", name)


def fetch_zip_member(url: str, member: str) -> bytes:
    with zipfile.ZipFile(HttpRangeFile(url)) as archive:
        for info in archive.infolist():
            if _member_name(info) == unicodedata.normalize("NFC", member):
                return archive.read(info)
    raise FileNotFoundError(f"Membre absent de l'archive : {member}")


def compare_html_text(entry: dict, new: Path) -> str:
    """Explain an HTML checksum mismatch: does the *text* differ, or only the markup?

    The reference is the text fingerprint `sha256_texte` recorded by the audit in
    sources.json, so the check also works after a fresh clone (data/raw is not in Git).
    """
    from phishrag.corpus import text_fingerprint

    if not entry.get("sha256_texte"):
        return "pas d'empreinte de texte dans sources.json (lancer audit_corpus.py)"
    same = text_fingerprint(new, "html") == entry["sha256_texte"]
    return ("contenu textuel identique (seuls scripts ou attributs HTML diffèrent)" if same
            else "CONTENU TEXTUEL MODIFIÉ depuis le téléchargement de référence")


# --------------------------------------------------------------------------- #
# Main loop
# --------------------------------------------------------------------------- #
def download_entry(entry: dict, dest_root: Path) -> bytes:
    url = entry["url"]
    if not allowed_by_robots(url):
        raise PermissionError(f"Interdit par robots.txt : {url}")
    if entry.get("zip_member"):
        return fetch_zip_member(url, entry["zip_member"])
    return http_get(url).content


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dest", type=Path, default=ROOT,
                        help="racine où recréer data/raw/... (défaut : le projet)")
    parser.add_argument("--force", action="store_true", help="re-télécharger même si le fichier existe")
    parser.add_argument("--only", nargs="*", help="identifiants à traiter (ex. pdf01 html03)")
    parser.add_argument("--update-metadata", action="store_true",
                        help="écrire sha256, taille et date dans sources.json")
    args = parser.parse_args()

    sources_path = path("sources")
    sources = json.loads(sources_path.read_text(encoding="utf-8"))
    errors, warnings = [], []

    for entry in sources:
        if args.only and entry["id"] not in args.only:
            continue
        target = args.dest / entry["fichier"]
        if target.exists() and not args.force:
            print(f"[=] {entry['id']:7} déjà présent : {entry['fichier']}")
            data = None
        else:
            try:
                data = download_entry(entry, args.dest)
            except Exception as exc:  # report and continue with the next document
                errors.append(f"{entry['id']}: {exc}")
                print(f"[!] {entry['id']:7} ÉCHEC : {exc}")
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            print(f"[+] {entry['id']:7} {len(data):>10,} o  {entry['fichier']}")

        digest = sha256_file(target)
        if args.update_metadata:
            if data is not None or not entry.get("date_telechargement"):
                entry["date_telechargement"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            entry["taille_octets"] = target.stat().st_size
            entry["sha256"] = digest
        elif entry.get("sha256") and entry["sha256"] != digest:
            msg = f"{entry['id']}: sha256 différent de sources.json"
            if entry["format"] == "html":
                # Living HTML pages change for harmless reasons (anti-bot scripts,
                # CSS classes): compare the extracted text, which is what the RAG uses.
                msg += " — " + compare_html_text(entry, target)
                warnings.append(msg)
            else:
                errors.append(msg)  # static files (PDF, TXT, DOCX) must be byte-identical
            print(f"[{'~' if entry['format'] == 'html' else '!'}] {msg}")

    if args.update_metadata:
        sources_path.write_text(json.dumps(sources, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"sources.json mis à jour ({len(sources)} entrées)")

    print(f"\nTerminé : {len(errors)} erreur(s), {len(warnings)} avertissement(s)")
    for w in warnings:
        print("  avertissement :", w)
    for e in errors:
        print("  erreur :", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
