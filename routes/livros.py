# Desenvolvido por: Guilherme Carvalho
from flask import Blueprint, request, jsonify
from database import get_db_connection
from routes import admin_required

livros_bp = Blueprint("livros", __name__, url_prefix="/livros")


@livros_bp.route("", methods=["GET"])
def listar_livros():
    conn = get_db_connection()
    query = """
        SELECT
            livros.id,
            livros.titulo,
            livros.ano,
            livros.autor_id,
            autores.nome AS autor_nome,
            autores.nacionalidade AS autor_nacionalidade
        FROM livros
        INNER JOIN autores ON livros.autor_id = autores.id
    """
    registros = conn.execute(query).fetchall()
    conn.close()

    livros = []
    for row in registros:
        livros.append({
            "id": row["id"],
            "titulo": row["titulo"],
            "ano": row["ano"],
            "autor": {
                "id": row["autor_id"],
                "nome": row["autor_nome"],
                "nacionalidade": row["autor_nacionalidade"]
            }
        })

    return jsonify(livros), 200


@livros_bp.route("/<int:id>", methods=["GET"])
def consultar_livro(id):
    conn = get_db_connection()
    query = """
        SELECT
            livros.id,
            livros.titulo,
            livros.ano,
            livros.autor_id,
            autores.nome AS autor_nome,
            autores.nacionalidade AS autor_nacionalidade
        FROM livros
        INNER JOIN autores ON livros.autor_id = autores.id
        WHERE livros.id = ?
    """
    row = conn.execute(query, (id,)).fetchone()
    conn.close()

    if not row:
        return jsonify({"erro": "Livro não encontrado."}), 404

    return jsonify({
        "id": row["id"],
        "titulo": row["titulo"],
        "ano": row["ano"],
        "autor": {
            "id": row["autor_id"],
            "nome": row["autor_nome"],
            "nacionalidade": row["autor_nacionalidade"]
        }
    }), 200


@livros_bp.route("", methods=["POST"])
@admin_required()
def cadastrar_livro():
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": "Corpo da requisição inválido ou ausente."}), 400

    titulo = dados.get("titulo", "").strip()
    ano = dados.get("ano")
    autor_id = dados.get("autor_id")

    if not titulo or autor_id is None:
        return jsonify({"erro": "Os campos 'titulo' e 'autor_id' são obrigatórios."}), 400

    if ano is not None and not isinstance(ano, int):
        return jsonify({"erro": "O campo 'ano' deve ser um número inteiro."}), 400

    conn = get_db_connection()
    autor = conn.execute(
        "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
        (autor_id,)
    ).fetchone()

    if not autor:
        conn.close()
        return jsonify({"erro": "O autor informado não existe."}), 404

    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
        (titulo, ano, autor_id)
    )
    conn.commit()
    livro_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "mensagem": "Livro cadastrado com sucesso.",
        "livro": {
            "id": livro_id,
            "titulo": titulo,
            "ano": ano,
            "autor": dict(autor)
        }
    }), 201


@livros_bp.route("/<int:id>", methods=["PUT"])
@admin_required()
def atualizar_livro(id):
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": "Corpo da requisição inválido ou ausente."}), 400

    titulo = dados.get("titulo", "").strip()
    ano = dados.get("ano")
    autor_id = dados.get("autor_id")

    if not titulo or autor_id is None:
        return jsonify({"erro": "Os campos 'titulo' e 'autor_id' são obrigatórios."}), 400

    if ano is not None and not isinstance(ano, int):
        return jsonify({"erro": "O campo 'ano' deve ser um número inteiro."}), 400

    conn = get_db_connection()
    livro = conn.execute("SELECT id FROM livros WHERE id = ?", (id,)).fetchone()
    if not livro:
        conn.close()
        return jsonify({"erro": "Livro não encontrado."}), 404

    autor = conn.execute(
        "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
        (autor_id,)
    ).fetchone()
    if not autor:
        conn.close()
        return jsonify({"erro": "O autor informado não existe."}), 404

    conn.execute(
        "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
        (titulo, ano, autor_id, id)
    )
    conn.commit()
    conn.close()

    return jsonify({
        "mensagem": "Livro atualizado com sucesso.",
        "livro": {
            "id": id,
            "titulo": titulo,
            "ano": ano,
            "autor": dict(autor)
        }
    }), 200


@livros_bp.route("/<int:id>", methods=["DELETE"])
@admin_required()
def excluir_livro(id):
    conn = get_db_connection()
    livro = conn.execute("SELECT id FROM livros WHERE id = ?", (id,)).fetchone()
    if not livro:
        conn.close()
        return jsonify({"erro": "Livro não encontrado."}), 404

    conn.execute("DELETE FROM livros WHERE id = ?", (id,))
    conn.commit()
    conn.close()

    return jsonify({"mensagem": "Livro excluído com sucesso."}), 200
