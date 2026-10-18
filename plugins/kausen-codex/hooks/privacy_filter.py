"""Conservative local collection/export filter. A heuristic, not a secrecy guarantee."""
import re
from pathlib import PurePosixPath

FILTER_VERSION = '2'
PRIVATE_PARTS = {'.ssh', '.aws', '.azure', '.gnupg', '.kube', '.config', '.git',
                 'keychains', 'cookies', 'login data', 'local storage', 'session storage'}
PRIVATE_FILES = re.compile(r'(^|/)(\.env(?:\..*)?|\.npmrc|\.pypirc|\.netrc|id_(?:rsa|ed25519)|credentials?(?:\..*)?|secrets?(?:\..*)?|.*\.(?:pem|key|p12|pfx|keystore|jks|db|sqlite|sqlite3))$', re.I)
SECRET = re.compile(
    r'-----BEGIN [A-Z ]*PRIVATE KEY-----|\bAKIA[0-9A-Z]{16}\b|'
    r'\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b|'
    r'\bsk-[A-Za-z0-9_-]{16,}\b|\bxox[baprs]-[A-Za-z0-9-]{12,}\b|'
    r'(?i:Bearer\s+[A-Za-z0-9._~+/=-]{8,})|'
    r'\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b|'
    r'[a-zA-Z][a-zA-Z0-9+.-]*://[^\s/@:]+:[^\s/@]+@|'
    r'(?i:\b(?:password|passwd|passphrase|client_secret|api[_-]?key|access_token|refresh_token|private_key|secret_key)\b[\"\x27]?\s*[:=]\s*[^\s,;}{]+)'
)
EMAIL = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')
PHONE = re.compile(r'(?<!\w)\+\d[\d ()-]{8,}\d(?!\w)')


def path_allowed(path):
    if not isinstance(path, str) or not path or '\x00' in path:
        return False
    normalized = path.replace('\\', '/')
    parts = PurePosixPath(normalized).parts
    return (not PurePosixPath(normalized).is_absolute() and '..' not in parts
            and not any(p.lower() in PRIVATE_PARTS for p in parts)
            and not PRIVATE_FILES.search(normalized) and not SECRET.search(normalized))


def sanitize_text(text):
    if not isinstance(text, str) or '\x00' in text or SECRET.search(text):
        return None
    return PHONE.sub('[PHONE]', EMAIL.sub('[EMAIL]', text))
