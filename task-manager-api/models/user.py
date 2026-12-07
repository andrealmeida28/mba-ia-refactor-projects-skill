import hashlib
import hmac

from werkzeug.security import check_password_hash, generate_password_hash

from database import db
from utils.constants import ROLE_ADMIN, ROLE_USER
from utils.helpers import utcnow

# Formato antigo (MD5 hex, sem salt). Só é aceito na verificação, para migrar no próximo login.
LEGACY_MD5_HEX_LENGTH = 32


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=ROLE_USER)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow)

    def to_dict(self):
        """Representação pública: o hash da senha nunca sai da aplicação."""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'active': self.active,
            'created_at': str(self.created_at),
        }

    def set_password(self, raw_password):
        self.password = generate_password_hash(raw_password)

    def has_legacy_password_hash(self):
        stored = self.password or ''
        return len(stored) == LEGACY_MD5_HEX_LENGTH and '$' not in stored

    def check_password(self, raw_password):
        """Verifica a senha; hashes legados válidos são refeitos (o chamador persiste)."""
        if self.has_legacy_password_hash():
            legacy_digest = hashlib.md5(raw_password.encode()).hexdigest()
            if not hmac.compare_digest(self.password, legacy_digest):
                return False
            self.set_password(raw_password)
            return True
        return check_password_hash(self.password, raw_password)

    def is_admin(self):
        return self.role == ROLE_ADMIN
