"""Criação do schema, seed de exemplo e manutenção (antes escondidos em get_db())."""
import logging

from ..utils.security import hash_password, is_password_hash

log = logging.getLogger(__name__)

_DDL = (
    """
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        descricao TEXT,
        preco REAL,
        estoque INTEGER,
        categoria TEXT,
        ativo INTEGER DEFAULT 1,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        email TEXT,
        senha TEXT,
        tipo TEXT DEFAULT 'cliente',
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS pedidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER REFERENCES usuarios(id) ON DELETE RESTRICT,
        status TEXT DEFAULT 'pendente',
        total REAL,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS itens_pedido (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pedido_id INTEGER REFERENCES pedidos(id) ON DELETE CASCADE,
        produto_id INTEGER REFERENCES produtos(id) ON DELETE RESTRICT,
        quantidade INTEGER,
        preco_unitario REAL
    )
    """,
)

_PRODUTOS_SEED = (
    ("Notebook Gamer", "Notebook potente para jogos", 5999.99, 10, "informatica"),
    ("Mouse Wireless", "Mouse sem fio ergonômico", 89.90, 50, "informatica"),
    ("Teclado Mecânico", "Teclado mecânico RGB", 299.90, 30, "informatica"),
    ("Monitor 27''", "Monitor 27 polegadas 144hz", 1899.90, 15, "informatica"),
    ("Headset Gamer", "Headset com microfone", 199.90, 25, "informatica"),
    ("Cadeira Gamer", "Cadeira ergonômica", 1299.90, 8, "moveis"),
    ("Webcam HD", "Webcam 1080p", 249.90, 20, "informatica"),
    ("Hub USB", "Hub USB 3.0 7 portas", 79.90, 40, "informatica"),
    ("SSD 1TB", "SSD NVMe 1TB", 449.90, 35, "informatica"),
    ("Camiseta Dev", "Camiseta estampa código", 59.90, 100, "vestuario"),
)

# Senhas de exemplo documentadas; gravadas somente como hash.
_USUARIOS_SEED = (
    ("Admin", "admin@loja.com", "admin123", "admin"),
    ("João Silva", "joao@email.com", "123456", "cliente"),
    ("Maria Santos", "maria@email.com", "senha123", "cliente"),
)


def create_tables(conn):
    for ddl in _DDL:
        conn.execute(ddl)
    conn.commit()


def seed_if_empty(conn):
    if conn.execute("SELECT COUNT(*) FROM produtos").fetchone()[0] > 0:
        return
    conn.executemany(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        _PRODUTOS_SEED,
    )
    conn.executemany(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
        [(nome, email, hash_password(senha), tipo) for nome, email, senha, tipo in _USUARIOS_SEED],
    )
    conn.commit()
    log.info("Banco populado com dados de exemplo")


def migrate_plaintext_passwords(conn):
    """Converte senhas legadas em texto puro (bancos criados pela versão anterior) para hash."""
    rows = conn.execute("SELECT id, senha FROM usuarios").fetchall()
    legadas = [(hash_password(r["senha"] or ""), r["id"]) for r in rows if not is_password_hash(r["senha"])]
    if legadas:
        conn.executemany("UPDATE usuarios SET senha = ? WHERE id = ?", legadas)
        conn.commit()
        log.warning("%d senha(s) em texto puro convertida(s) para hash", len(legadas))


def initialize(conn):
    create_tables(conn)
    seed_if_empty(conn)
    migrate_plaintext_passwords(conn)


def reset(conn):
    """Apaga todos os dados (somente via CLI `flask --app app reset-db`)."""
    for tabela in ("itens_pedido", "pedidos", "produtos", "usuarios"):
        conn.execute(f"DELETE FROM {tabela}")  # nomes fixos, sem entrada externa
    conn.commit()
