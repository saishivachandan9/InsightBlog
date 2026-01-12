
from flask import Flask, request, jsonify, send_from_directory
import logging
from logging.handlers import RotatingFileHandler
import os

app = Flask(__name__)

# -------------------------
# Logging Configuration
# -------------------------
log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app.log')

# Create rotating log file handler
handler = RotatingFileHandler(log_path, maxBytes=100000, backupCount=1)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
handler.setLevel(logging.INFO)

# Attach to Flask app logger
app.logger.addHandler(handler)
app.logger.setLevel(logging.INFO)

# Redirect Werkzeug logs (Flask’s internal server logs) to same file
werkzeug_logger = logging.getLogger('werkzeug')
werkzeug_logger.setLevel(logging.INFO)
werkzeug_logger.addHandler(handler)

# -------------------------
# In-memory data store
# -------------------------
blogs = []

@app.route('/')
def home():
    """Serve the frontend single-page app (static/index.html)."""
    app.logger.info("Serving frontend at /")
    return send_from_directory('static', 'index.html')

@app.route('/blogs', methods=['GET'])
def get_blogs():
    app.logger.info("GET /blogs called.")
    return jsonify(blogs)

@app.route('/blogs', methods=['POST'])
def add_blog():
    data = request.get_json()
    blogs.append(data)
    app.logger.info(f"POST /blogs - New blog added: {data}")
    return jsonify({"message": "Blog added successfully!"}), 201

@app.route('/blogs/<int:index>', methods=['PUT'])
def update_blog(index):
    data = request.get_json()
    blogs[index] = data
    app.logger.info(f"PUT /blogs/{index} - Blog updated: {data}")
    return jsonify({"message": "Blog updated successfully!"})

@app.route('/blogs/<int:index>', methods=['DELETE'])
def delete_blog(index):
    deleted_blog = blogs.pop(index)
    app.logger.info(f"DELETE /blogs/{index} - Blog deleted: {deleted_blog}")
    return jsonify({"message": "Blog deleted!"})

if __name__ == '__main__':
    app.logger.info("Starting Blog API Flask app...")
    app.run(host='0.0.0.0', port=5000)
