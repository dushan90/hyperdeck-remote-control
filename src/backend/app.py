import logging

from flask import Flask
from flask_cors import CORS

from src.backend.routes import hyperdeck_bp

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize the Flask application
app = Flask(__name__)

# Enable Cross-Origin Resource Sharing (CORS) for all routes.
CORS(app)

# Register the blueprint
app.register_blueprint(hyperdeck_bp)

if __name__ == '__main__':
    # Setting host='0.0.0.0' makes the server externally visible,
    # which is necessary for the front-end to connect to it.
    # The debug=True flag provides helpful error messages during development.
    app.run(host='0.0.0.0', port=5000, debug=True)
