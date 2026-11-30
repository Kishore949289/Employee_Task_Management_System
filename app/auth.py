import hashlib
import hmac
import secrets
from .validation import validate_password
from .errors import AuthenticationError, AuthorizationError

def hash_password(password, salt=None):
    validate_password(password)
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 180000)
    return f"{salt}${digest.hex()}"

def verify_password(password, stored_hash):
    try:
        salt, expected = stored_hash.split("$", 1)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 180000).hex()
        return hmac.compare_digest(actual, expected)
    except (ValueError, AttributeError):
        return False

class SessionManager:
    def __init__(self):
        self._sessions = {}

    def create(self, user):
        token = secrets.token_urlsafe(32)
        self._sessions[token] = dict(user)
        return token

    def get(self, token):
        if token is None:
            return None
        return self._sessions.get(token)

    def require(self, token, role=None):
        user = self.get(token)
        if user is None:
            raise AuthenticationError("Please log in.")
        if role is not None and user.get("role") != role:
            raise AuthorizationError("You do not have permission.")
        return user

    def remove(self, token):
        if token in self._sessions:
            del self._sessions[token]
