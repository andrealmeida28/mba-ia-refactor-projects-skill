"""Acesso a dados de usuários (somente consultas parametrizadas)."""
from ..models.entities import Usuario

_SELECT = "SELECT id, nome, email, senha AS senha_hash, tipo, criado_em FROM usuarios"


def _to_entity(row):
    return Usuario(**{k: row[k] for k in row.keys()}) if row else None


class UsuarioRepository:
    def __init__(self, db):
        self._db = db

    def list_all(self):
        return [_to_entity(r) for r in self._db().execute(_SELECT).fetchall()]

    def get(self, usuario_id):
        return _to_entity(self._db().execute(f"{_SELECT} WHERE id = ?", (usuario_id,)).fetchone())

    def get_by_email(self, email):
        row = self._db().execute(f"{_SELECT} WHERE email = ? ORDER BY id LIMIT 1", (email,)).fetchone()
        return _to_entity(row)

    def exists(self, usuario_id):
        return self._db().execute("SELECT 1 FROM usuarios WHERE id = ?", (usuario_id,)).fetchone() is not None

    def create(self, nome, email, senha_hash, tipo):
        cur = self._db().execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, senha_hash, tipo),
        )
        return cur.lastrowid

    def count(self):
        return self._db().execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
