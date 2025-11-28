from flask import Flask, request, jsonify
import time
import secrets

app = Flask(__name__)

# Banco de dados simples em memória
# Se quiser persistência, depois migra pra MongoDB, JSON ou Firebase
keys_db = {}

def generate_key(days=30):
    """Gera uma key única com expiração."""
    key = secrets.token_hex(8).upper()
    expire = int(time.time()) + (days * 86400)
    keys_db[key] = {"hwid": None, "expire": expire}
    return key

@app.route("/")
def home():
    return "Servidor de Licenças - Beco dos Primos Max"

# Painel admin (via POST)
@app.route("/admin/generate", methods=["POST"])
def admin_generate():
    data = request.json
    days = data.get("days", 30)
    key = generate_key(days)
    return jsonify({"key": key})

# Validação do cliente
@app.route("/validate", methods=["POST"])
def validate_key():
    data = request.json
    key = data.get("key")
    hwid = data.get("hwid")

    if key not in keys_db:
        return jsonify({"status": "invalid"})

    info = keys_db[key]

    # Expiração
    if info["expire"] < time.time():
        return jsonify({"status": "expired"})

    # Primeira ativação → vincula HWID
    if info["hwid"] is None:
        info["hwid"] = hwid
        return jsonify({"status": "ok"})

    # Ativada em outra máquina
    if info["hwid"] != hwid:
        return jsonify({"status": "locked"})

    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
