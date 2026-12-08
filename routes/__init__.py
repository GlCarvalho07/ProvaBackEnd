# Desenvolvido por: Guilherme Carvalho
from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request


def admin_required():
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            if claims.get("perfil") != "administrador":
                return jsonify({
                    "erro": "Acesso negado. Apenas administradores podem realizar esta operação."
                }), 403
            return fn(*args, **kwargs)
        return decorator
    return wrapper
