import sqlite3


def conectar(db_path: str = "despensa.db") -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def inicializar_banco(db_path: str = "despensa.db") -> None:
    with conectar(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS itens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                categoria TEXT NOT NULL,
                quantidade_atual INTEGER NOT NULL DEFAULT 0,
                quantidade_minima INTEGER NOT NULL DEFAULT 1,
                solicitado_por TEXT NOT NULL
            )
            """
        )
        conn.commit()


def adicionar_item(
    nome: str,
    categoria: str,
    quantidade_atual: int,
    quantidade_minima: int,
    solicitado_por: str,
    db_path: str = "despensa.db",
) -> int:
    if not nome.strip() or not solicitado_por.strip():
        raise ValueError("Nome do item e responsável são obrigatórios.")
    if quantidade_atual < 0 or quantidade_minima < 0:
        raise ValueError("Quantidades não podem ser negativas.")

    with conectar(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO itens (nome, categoria, quantidade_atual, quantidade_minima, solicitado_por)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                nome.strip(),
                categoria.strip() or "Geral",
                int(quantidade_atual),
                int(quantidade_minima),
                solicitado_por.strip(),
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)


def listar_itens(db_path: str = "despensa.db") -> list[dict]:
    with conectar(db_path) as conn:
        linhas = conn.execute("SELECT * FROM itens ORDER BY id DESC").fetchall()

    resultado = []
    for linha in linhas:
        item = dict(linha)
        precisa_comprar = item["quantidade_atual"] <= item["quantidade_minima"]
        item["status"] = "Comprar" if precisa_comprar else "OK"
        item["sugestao_compra"] = (
            max(1, (item["quantidade_minima"] * 2) - item["quantidade_atual"])
            if precisa_comprar
            else 0
        )
        resultado.append(item)
    return resultado


def atualizar_quantidade(
    item_id: int, nova_quantidade: int, db_path: str = "despensa.db"
) -> None:
    if nova_quantidade < 0:
        raise ValueError("A quantidade não pode ser negativa.")
    with conectar(db_path) as conn:
        conn.execute(
            "UPDATE itens SET quantidade_atual = ? WHERE id = ?",
            (int(nova_quantidade), int(item_id)),
        )
        conn.commit()


def excluir_item(item_id: int, db_path: str = "despensa.db") -> None:
    with conectar(db_path) as conn:
        conn.execute("DELETE FROM itens WHERE id = ?", (int(item_id),))
        conn.commit()  