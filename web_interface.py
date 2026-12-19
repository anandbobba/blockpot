from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO
import threading
import time
import os
import secrets
import sys

# Import the monitoring script
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from command_monitor import start_monitoring

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('BLOCKPOT_SECRET_KEY') or secrets.token_hex(32)
socketio = SocketIO(app)  # same-origin only

# Monitoring configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.environ.get('BLOCKPOT_LOG_FILE', os.path.join(BASE_DIR, 'logs', 'cowrie.json'))
MODEL_PATH = os.environ.get('BLOCKPOT_MODEL_PATH', os.path.join(BASE_DIR, 'trained_command_classifier'))

# Start the monitoring process
processor, observer = start_monitoring(LOG_FILE, MODEL_PATH)

@app.route('/')
def index():
    """Render the main dashboard page"""
    return render_template('index.html')

@app.route('/api/commands')
def get_commands():
    """API endpoint to get the latest commands"""
    commands = processor.get_latest_commands()
    return jsonify(commands)

def background_thread():
    """Background thread that sends new command data to clients"""
    last_count = 0
    while True:
        commands = processor.get_latest_commands()
        current_count = len(commands)
        
        # If we have new commands, emit them
        if current_count > last_count:
            socketio.emit('new_commands', 
                          {'commands': commands[last_count:current_count]})
            last_count = current_count
        
        # Sleep for a short time
        socketio.sleep(1)

@socketio.on('connect')
def handle_connect():
    """Handle client connections"""
    # Start the background thread when the first client connects
    if not app.config.get('thread_running', False):
        app.config['thread_running'] = True
        thread = threading.Thread(target=background_thread)
        thread.daemon = True
        thread.start()

if __name__ == '__main__':
    socketio.run(app, host='127.0.0.1', port=5000)
