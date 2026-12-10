from flask import Flask, request, jsonify
import sqlite3, re

app = Flask(__name__)
DB_NAME = "users.db"

def get_db():
    conn = sqlite3.connect(DB_NAME, timeout=10,check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''CREATE TABLE IF NOT EXISTS users
        (id INTEGER PRIMARY KEY AUTOINCREMENT,
         name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
         age INTEGER, city TEXT, salary REAL)''')
    conn.commit()
    conn.close()

def validate(data):
    if not data.get("name") or not data.get("email"):
        return "Name and Email are required"
    if not re.match(r"[^@]+@[^@]+\.[^@]+", data["email"]):
        return "Invalid email format"
    if "age" in data and (not isinstance(data["age"], int) or data["age"] < 0 or data["age"] > 120):
        return "Age must be between 0 and 120"
    return None

@app.route('/')
def home():
    return jsonify({"message": "YR NOVATECH - Task 3 REST API", "intern": "Pratibha Chavan"})

@app.route('/api/users', methods=['GET'])
def get_users():
    conn = get_db()
    city = request.args.get('city')
    if city:
        users = conn.execute("SELECT * FROM users WHERE city=?", (city,)).fetchall()
    else:
        users = conn.execute("SELECT * FROM users").fetchall()
    conn.close()
    return jsonify({"count": len(users), "users": [dict(u) for u in users]})

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    conn.close()
    if not user: return jsonify({"error": "User not found"}), 404
    return jsonify({"user": dict(user)})

@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    err = validate(data)
    if err: return jsonify({"error": "Validation failed", "message": err}), 400
    try:
        conn = get_db()
        cur = conn.execute("INSERT INTO users (name,email,age,city,salary) VALUES (?,?,?,?,?)",
            (data["name"], data["email"], data.get("age"), data.get("city"), data.get("salary")))
        conn.commit()
        uid = cur.lastrowid
        conn.close()
        return jsonify({"message": "User created", "id": uid}), 201
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"error": "Email already exists"}), 409

@app.route('/api/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    data = request.get_json()
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    if not user:
        conn.close(); return jsonify({"error": "User not found"}), 404
    conn.execute("UPDATE users SET name=?, city=?, salary=? WHERE id=?",
        (data.get("name", user["name"]), data.get("city", user["city"]), data.get("salary", user["salary"]), user_id))
    conn.commit()
    updated = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    conn.close()
    return jsonify({"message": "User updated", "user": dict(updated)})

@app.route('/api/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    if not user:
        conn.close(); return jsonify({"error": "User not found"}), 404
    conn.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit(); conn.close()
    return jsonify({"message": "User deleted"})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)