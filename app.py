from flask import Flask, jsonify, send_from_directory, request
from pathlib import Path
import os
import sys
import argparse
import socket
import logging

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

@app.route("/")
def serve_smoke_test():
    """
    Serve the smoke-test HTML page for quick UI preview.
    The file 'test_index.html' must be located in the same directory as this app.py.
    """
    base_dir = Path(__file__).resolve().parent
    file_path = base_dir / "test_index.html"
    if not file_path.is_file():
        logging.error(f"Smoke test HTML file not found at {file_path}")
        return "Smoke test page not found.", 404
    return send_from_directory(base_dir, "test_index.html")


@app.route("/api/health")
def health_check():
    """
    Health check endpoint for automated monitoring.
    Returns a simple JSON indicating service status.
    """
    response = {"status": "ok"}
    return jsonify(response), 200


def find_free_port():
    """
    Find a free port on localhost by binding to port 0.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


def parse_cli_args():
    """
    Parse command line arguments for host and port.
    """
    parser = argparse.ArgumentParser(description="Run Flask app for carpool backend.")
    parser.add_argument(
        "--host",
        type=str,
        default="0.0.0.0",
        help="Host IP to listen on (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        help="Port number to listen on (overrides env vars and random port)"
    )
    args, unknown = parser.parse_known_args()
    return args.host, args.port


if __name__ == "__main__":
    host_arg, port_arg = parse_cli_args()

    # Determine port precedence:
    # CLI argument > PREVIEW_SERVER_PORT env var > PORT env var > random free port
    port_env_preview = os.getenv("PREVIEW_SERVER_PORT")
    port_env = os.getenv("PORT")

    try:
        port = (
            port_arg
            or (int(port_env_preview) if port_env_preview and port_env_preview.isdigit() else None)
            or (int(port_env) if port_env and port_env.isdigit() else None)
            or find_free_port()
        )
    except Exception as e:
        logging.error(f"Error determining port: {e}")
        port = find_free_port()

    logging.info(f"Starting Flask app on {host_arg}:{port} (debug=False)")
    # Critical: debug=False to avoid multiprocessing semaphore leaks
    app.run(host=host_arg, port=port, debug=False)