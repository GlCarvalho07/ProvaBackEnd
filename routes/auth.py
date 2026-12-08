# Desenvolvido por: Guilherme Carvalho
import sqlite3
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from database import get_db_connection

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/cadastro", methods=["POST"])
def cadastro():
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": "Corpo da requisição inválido ou ausente."}), 400

    nome = dados.get("nome", "").strip()
    email = dados.get("email", "").strip().lower()
    senha = dados.get("senha", "")
    perfil = dados.get("perfil", "usuario").strip().lower()

    if not nome or not email or not senha:
        return jsonify({"erro": "Os campos 'nome', 'email' e 'senha' são obrigatórios."}), 400

    if perfil not in ("usuario", "administrador"):
        return jsonify({"erro": "O perfil deve ser 'usuario' ou 'administrador'."}), 400

    senha_hash = generate_password_hash(senha)

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?)",
            (nome, email, senha_hash, perfil)
        )
        conn.commit()
        usuario_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        return jsonify({"erro": "Já existe um usuário cadastrado com este e-mail."}), 409
    finally:
        conn.close()

    return jsonify({
        "mensagem": "Usuário cadastrado com sucesso.",
        "usuario": {
            "id": usuario_id,
            "nome": nome,
            "email": email,
            "perfil": perfil
        }
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": "Corpo da requisição inválido ou ausente."}), 400

    email = dados.get("email", "").strip().lower()
    senha = dados.get("senha", "")

    if not email or not senha:
        return jsonify({"erro": "Os campos 'email' e 'senha' são obrigatórios."}), 400

    conn = get_db_connection()
    usuario = conn.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
    conn.close()

    if not usuario or not check_password_hash(usuario["senha"], senha):
        return jsonify({"erro": "Credenciais inválidas."}), 401

    token = create_access_token(
        identity=str(usuario["id"]),
        additional_claims={"perfil": usuario["perfil"], "email": usuario["email"]}
    )

    return jsonify({
        "mensagem": "Login realizado com sucesso.",
        "access_token": token
    }), 200


@auth_bp.route("/perfil", methods=["GET"])
@jwt_required()
def perfil():
    usuario_id = get_jwt_identity()

    conn = get_db_connection()
    usuario = conn.execute(
        "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
        (usuario_id,)
    ).fetchone()
    conn.close()

    if not usuario:
        return jsonify({"erro": "Usuário não encontrado."}), 404

    return jsonify(dict(usuario)), 200
