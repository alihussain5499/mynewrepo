from flask import Flask, request, jsonify
from flasgger import Swagger

app = Flask(__name__)

# ----------------------------
# Swagger Configuration
# ----------------------------
app.config["SWAGGER"] = {
    "title": "Flask User CRUD API",
    "version": "1.0",
    "description": "REST CRUD API with Swagger Documentation",
    "uiversion": 3
}

swagger = Swagger(app)

# ----------------------------
# In-memory Database
# ----------------------------
users = {}
next_id = 1


# ----------------------------
# Home
# ----------------------------
@app.route("/", methods=["GET"])
def home():
    """
    Home
    ---
    tags:
      - Home
    responses:
      200:
        description: API Information
    """
    return jsonify({
        "message": "Welcome to Flask REST CRUD API",
        "swagger": "http://127.0.0.1:5000/apidocs/",
        "endpoints": {
            "GET": "/users",
            "GET BY ID": "/users/{id}",
            "POST": "/users",
            "PUT": "/users/{id}",
            "PATCH": "/users/{id}",
            "DELETE BY ID": "/users/{id}",
            "DELETE BY NAME": "/users/name/{name}"
        }
    })


# ----------------------------
# Create User
# ----------------------------
@app.route("/users", methods=["POST"])
def create_user():
    """
    Create User
    ---
    tags:
      - Users
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - name
            - email
          properties:
            name:
              type: string
              example: John
            email:
              type: string
              example: john@example.com
    responses:
      201:
        description: User Created
    """
    global next_id

    data = request.get_json()

    if not data:
        return jsonify({"error": "JSON body required"}), 400

    name = data.get("name")
    email = data.get("email")

    if not name or not email:
        return jsonify({"error": "Name and Email are required"}), 400

    user = {
        "id": next_id,
        "name": name,
        "email": email
    }

    users[next_id] = user
    next_id += 1

    return jsonify({
        "message": "User created successfully",
        "user": user
    }), 201


# ----------------------------
# Get All Users
# ----------------------------
@app.route("/users", methods=["GET"])
def get_all_users():
    """
    Get All Users
    ---
    tags:
      - Users
    responses:
      200:
        description: List of Users
    """
    return jsonify(list(users.values())), 200


# ----------------------------
# Get User by ID
# ----------------------------
@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    """
    Get User By ID
    ---
    tags:
      - Users
    parameters:
      - in: path
        name: user_id
        required: true
        type: integer
    responses:
      200:
        description: User Found
      404:
        description: User Not Found
    """
    user = users.get(user_id)

    if not user:
        return jsonify({"error": "User not found"}), 404

    return jsonify(user), 200


# ----------------------------
# Update User (PUT)
# ----------------------------
@app.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    """
    Replace User
    ---
    tags:
      - Users
    consumes:
      - application/json
    parameters:
      - in: path
        name: user_id
        required: true
        type: integer
      - in: body
        name: body
        schema:
          type: object
          required:
            - name
            - email
          properties:
            name:
              type: string
            email:
              type: string
    responses:
      200:
        description: User Updated
    """
    user = users.get(user_id)

    if not user:
        return jsonify({"error": "User not found"}), 404

    data = request.get_json()

    if not data:
        return jsonify({"error": "JSON body required"}), 400

    if "name" not in data or "email" not in data:
        return jsonify({
            "error": "PUT requires both name and email"
        }), 400

    user["name"] = data["name"]
    user["email"] = data["email"]

    return jsonify({
        "message": "User updated successfully",
        "user": user
    })


# ----------------------------
# Partial Update (PATCH)
# ----------------------------
@app.route("/users/<int:user_id>", methods=["PATCH"])
def patch_user(user_id):
    """
    Partially Update User
    ---
    tags:
      - Users
    consumes:
      - application/json
    parameters:
      - in: path
        name: user_id
        required: true
        type: integer
      - in: body
        name: body
        schema:
          type: object
          properties:
            name:
              type: string
            email:
              type: string
    responses:
      200:
        description: User Partially Updated
    """
    user = users.get(user_id)

    if not user:
        return jsonify({"error": "User not found"}), 404

    data = request.get_json()

    if not data:
        return jsonify({"error": "JSON body required"}), 400

    if "name" in data:
        user["name"] = data["name"]

    if "email" in data:
        user["email"] = data["email"]

    return jsonify({
        "message": "User partially updated successfully",
        "user": user
    })


# ----------------------------
# Delete by ID
# ----------------------------
@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    """
    Delete User By ID
    ---
    tags:
      - Users
    parameters:
      - in: path
        name: user_id
        required: true
        type: integer
    responses:
      200:
        description: User Deleted
    """
    if user_id not in users:
        return jsonify({"error": "User not found"}), 404

    deleted = users.pop(user_id)

    return jsonify({
        "message": "User deleted successfully",
        "user": deleted
    })


# ----------------------------
# Delete by Name
# ----------------------------
@app.route("/users/name/<string:name>", methods=["DELETE"])
def delete_by_name(name):
    """
    Delete User By Name
    ---
    tags:
      - Users
    parameters:
      - in: path
        name: name
        required: true
        type: string
    responses:
      200:
        description: User Deleted
      404:
        description: User Not Found
    """
    for user_id, user in list(users.items()):
        if user["name"].lower() == name.lower():
            deleted = users.pop(user_id)

            return jsonify({
                "message": "User deleted successfully",
                "user": deleted
            })

    return jsonify({"error": "User not found"}), 404


# ----------------------------
# Run Application
# ----------------------------
if __name__ == "__main__":
    app.run(debug=True)
