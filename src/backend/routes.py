import logging
from typing import Any
from flask import Blueprint, jsonify, request

from src.backend.exceptions import (
    CommandExecutionError,
    DeviceConnectionError,
    HyperDeckError,
)
from src.backend.services import execute_hyperdeck_command
from src.backend.utils import validate_command, validate_hyperdeck_ip

# Configure logging
logger = logging.getLogger(__name__)

# Define a blueprint for the routes
hyperdeck_bp = Blueprint('hyperdeck', __name__)

@hyperdeck_bp.route('/health', methods=['GET'])
def health_check() -> tuple[Any, int]:
    """Basic health check for the backend server."""
    return jsonify({'status': 'healthy'}), 200

@hyperdeck_bp.route('/hyperdeck-command', methods=['POST'])
def hyperdeck_command() -> tuple[Any, int]:
    """
    Handles POST requests from the front-end to send commands to the HyperDeck.
    The front-end sends a JSON object with 'ip' and 'command' fields.
    """
    # 1. Parse the incoming JSON request.
    try:
        data = request.json
        hyperdeck_ip = data.get('ip')
        command = data.get('command')

        if not hyperdeck_ip or not command:
            logger.warning(f"Received request with missing IP or command: {data}")
            return jsonify({
                'success': False,
                'message': 'Missing IP address or command.'
            }), 400

        if not validate_hyperdeck_ip(hyperdeck_ip):
            logger.warning(f"Invalid IP address received: {hyperdeck_ip}")
            return jsonify({
                'success': False,
                'message': f"Invalid IP address: {hyperdeck_ip}"
            }), 400

        if not validate_command(command):
            logger.warning(f"Invalid command received: {command}")
            return jsonify({
                'success': False,
                'message': f"Invalid command: {command}"
            }), 400

    except Exception as e:
        logger.error(f"Failed to parse JSON payload: {e}")
        return jsonify({
            'success': False,
            'message': f'Invalid JSON payload: {e}'
        }), 400

    try:
        result = execute_hyperdeck_command(hyperdeck_ip, command)

        # If the service layer successfully executed the command, return a success response.
        return jsonify({
            'success': result.success,
            'message': result.message,
            'hyperdeck_response': result.response,
            'inputSource': result.input_source,
            'inputFormat': result.input_format,
            'timecode': result.timecode,
            'status': result.status,
            'audioChannels': result.audio_channels,
        })

    except DeviceConnectionError as e:
        logger.error(f"Connection error for {hyperdeck_ip}: {e}")
        return jsonify({
            'success': False,
            'message': str(e),
            'hyperdeck_response': None,
            'inputSource': None,
            'inputFormat': None
        }), 503
    except CommandExecutionError as e:
        logger.error(f"Execution error for {hyperdeck_ip}: {e}")
        return jsonify({
            'success': False,
            'message': str(e),
            'hyperdeck_response': getattr(e, 'response', None),
            'inputSource': getattr(e, 'input_source', None),
            'inputFormat': getattr(e, 'input_format', None)
        }), 500
    except HyperDeckError as e:
        logger.error(f"General HyperDeck error for {hyperdeck_ip}: {e}")
        return jsonify({
            'success': False,
            'message': f"HyperDeck Error: {e}",
            'hyperdeck_response': None,
            'inputSource': None,
            'inputFormat': None
        }), 500
    except Exception as e:
        logger.exception(f"Unexpected error for {hyperdeck_ip}: {e}")
        return jsonify({
            'success': False,
            'message': f"An unexpected error occurred: {e}",
            'hyperdeck_response': None,
            'inputSource': None,
            'inputFormat': None
        }), 500
