import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from pymongo import MongoClient
import redis
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app) 

db_mysql = mysql.connector.connect(
    host="localhost",
    user="root",
    password="your_mysql_password",
    database="user_system"
)

mongo_client = MongoClient("mongodb://localhost:27017/")
db_mongo = mongo_client["user_profiles"]
profiles_col = db_mongo["profiles"]

r_client = redis.Redis(host='localhost', port=6379, decode_responses=True)



@app.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"error": "Missing fields"}), 400

    hashed_pw = generate_password_hash(password)

    try:
        cursor = db_mysql.cursor(prepared=True)
        sql = "INSERT INTO users (username, password) VALUES (%s, %s)"
        cursor.execute(sql, (username, hashed_pw))
        db_mysql.commit()
        
        profiles_col.insert_one({
            "username": username,
            "age": "",
            "dob": "",
            "contact": ""
        })
        
        return jsonify({"status": "success", "message": "User registered"}), 201
    except mysql.connector.Error as err:
        return jsonify({"error": str(err)}), 500
    finally:
        cursor.close()

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    cursor = db_mysql.cursor(prepared=True)
    sql = "SELECT password FROM users WHERE username = %s"
    cursor.execute(sql, (username,))
    result = cursor.fetchone()
    cursor.close()

    if result:
        stored_hash = result[0].decode('utf-8') if isinstance(result[0], bytes) else result[0]
        
        if check_password_hash(stored_hash, password):
            session_token = str(uuid.uuid4())
            
            r_client.setex(session_token, 3600, username)
            
            return jsonify({
                "status": "success",
                "token": session_token,
                "username": username
            })

    return jsonify({"error": "Invalid credentials"}), 401


@app.route('/get_profile', methods=['POST'])
def get_profile():
    token = request.json.get('token')
    
    username = r_client.get(token)
    
    if not username:
        return jsonify({"error": "Session expired or invalid"}), 401

    user_data = profiles_col.find_one({"username": username}, {"_id": 0})
    return jsonify(user_data)

@app.route('/update_profile', methods=['POST'])
def update_profile():
    data = request.json
    token = data.get('token')
    
    # VALIDATE SESSION VIA REDIS
    username = r_client.get(token)
    
    if not username:
        return jsonify({"error": "Unauthorized"}), 401

    new_values = {
        "$set": {
            "age": data.get('age'),
            "dob": data.get('dob'),
            "contact": data.get('contact')
        }
    }
    profiles_col.update_one({"username": username}, new_values)
    
    return jsonify({"status": "success", "message": "Profile updated in MongoDB"})

if __name__ == '__main__':
    # Running on port 5000
    app.run(host='0.0.0.0', port=5000, debug=True)