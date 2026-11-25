from flask import Flask, request, jsonify
import jwt

app = Flask(__name__)

SECRET_KEY = "supersecret123"

users = {
    "yacin": {"password": "pass123", "role": "user"},
    "admin": {"password": "adminpass", "role": "admin"}
}

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    user = users.get(username)
    if not user or user["password"] != password:
        return jsonify({"error": "invalid credentials"}), 401

    payload = {"username": username, "role": user["role"]}
    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    return jsonify({"token": token})

@app.route("/admin", methods=["GET"])
def admin():
    auth_header = request.headers.get("Authorization", "")
    token = auth_header.replace("Bearer ", "")

    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        return jsonify({"error": "invalid token"}), 401

    if decoded.get("role") != "admin":
        return jsonify({"error": "forbidden"}), 403

    return jsonify({"message": f"Welcome admin {decoded['username']}"})


@app.route("/admin-vulnerable", methods=["GET"])
def admin_vulnerable():
    auth_header = request.headers.get("Authorization", "")
    token = auth_header.replace("Bearer ", "")

    unverified_header = jwt.get_unverified_header(token)
    alg = unverified_header.get("alg")

    try:
        if alg == "none":
            decoded = jwt.decode(token, options={"verify_signature": False}, algorithms=["none"])
        else:
            decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        return jsonify({"error": "invalid token"}), 401

    if decoded.get("role") != "admin":
        return jsonify({"error": "forbidden"}), 403

    return jsonify({"message": f"Welcome admin {decoded['username']}"})

if __name__ == "__main__":
    app.run(debug=True, port=5000)