from datetime import timedelta
from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from database import init_db
from routes.autores import autores_bp
from routes.livros import livros_bp
from routes.auth import auth_bp


def create_app():
    app = Flask(__name__)

    app.config["JWT_SECRET_KEY"] = "chave-super-secreta-biblioteca-api-2026"
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=2)

    jwt = JWTManager(app)
    init_db()

    app.register_blueprint(autores_bp)
    app.register_blueprint(livros_bp)
    app.register_blueprint(auth_bp)

    @jwt.unauthorized_loader
    def unauthorized_callback(reason):
        return jsonify({"erro": "Token de autenticação ausente ou inválido.", "detalhes": reason}), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(reason):
        return jsonify({"erro": "Token JWT inválido.", "detalhes": reason}), 422

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({"erro": "O token JWT expirou. Faça login novamente."}), 401

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"erro": "Recurso ou rota não encontrada."}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"erro": "Método HTTP não permitido para esta rota."}), 405

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"erro": "Erro interno no servidor."}), 500

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)