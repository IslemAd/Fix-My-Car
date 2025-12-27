from flask import Blueprint, jsonify

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Health check endpoint."""
    return jsonify({
        'status': 'ok',
        'message': 'Fix My Car API is running',
        'version': '1.0.0'
    })


@main_bp.route('/health')
def health():
    """Health check endpoint."""
    return jsonify({'status': 'healthy'})

