import hashlib
import hmac
import os

from paa.config import PBKDF2_ITERATIONS


class PasswordHasher:
    """Salted PBKDF2-HMAC-SHA256 (stdlib only). Stored format: pbkdf2_sha256$iters$salt$hash (C1)."""

    def __init__(self, iterations: int = PBKDF2_ITERATIONS):
        self._iterations = iterations

    def hash(self, password: str) -> str:
        salt = os.urandom(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, self._iterations)
        return f"pbkdf2_sha256${self._iterations}${salt.hex()}${digest.hex()}"

    def verify(self, password: str, stored: str) -> bool:
        try:
            _, iters, salt_hex, hash_hex = stored.split("$")
            digest = hashlib.pbkdf2_hmac(
                "sha256", password.encode(), bytes.fromhex(salt_hex), int(iters))
        except (ValueError, TypeError):
            return False
        return hmac.compare_digest(digest.hex(), hash_hex)
