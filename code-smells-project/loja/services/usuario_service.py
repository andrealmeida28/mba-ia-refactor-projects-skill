"""Casos de uso de usuários e autenticação."""
import logging

from ..database.connection import transaction
from ..errors import ConflictError, NotFoundError, UnauthorizedError
from ..models.constants import TIPO_CLIENTE
from ..utils.security import hash_password, issue_token, read_token, verify_password

log = logging.getLogger(__name__)


class UsuarioService:
    def __init__(self, db, usuarios):
        self._db = db
        self._usuarios = usuarios

    def listar(self):
        return self._usuarios.list_all()

    def buscar_por_id(self, usuario_id):
        usuario = self._usuarios.get(usuario_id)
        if usuario is None:
            raise NotFoundError("Usuário não encontrado")
        return usuario

    def criar(self, nome, email, senha):
        with transaction(self._db()):
            if self._usuarios.get_by_email(email) is not None:
                raise ConflictError("Email já cadastrado")
            usuario_id = self._usuarios.create(nome, email, hash_password(senha), TIPO_CLIENTE)
        log.info("Usuário criado: id=%s", usuario_id)
        return usuario_id


class AuthService:
    def __init__(self, usuarios, secret_key, token_max_age):
        self._usuarios = usuarios
        self._secret_key = secret_key
        self._max_age = token_max_age

    def autenticar(self, email, senha):
        """Devolve (usuario, token) ou lança UnauthorizedError."""
        usuario = self._usuarios.get_by_email(email)
        if usuario is None or not verify_password(senha, usuario.senha_hash):
            log.info("Falha de login")
            raise UnauthorizedError("Email ou senha inválidos")
        log.info("Login bem-sucedido: usuario id=%s", usuario.id)
        token = issue_token(self._secret_key, {"uid": usuario.id, "tipo": usuario.tipo})
        return usuario, token

    def identificar(self, token):
        """Payload do token válido ou None."""
        if not token:
            return None
        return read_token(self._secret_key, token, self._max_age)
