# Flask API Server - J.A.R.V.I.S.

from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
import os
from datetime import datetime

load_dotenv()

app = Flask(__name__)
CORS(app)

# Import services
from ai_engine import AIEngine
from security_monitor import SecurityMonitor
from tts_service import TTSService
from home_automation import HomeAutomation

# Initialize services
ai_engine = AIEngine()
security_monitor = SecurityMonitor()
tts_service = TTSService()
home_automation = HomeAutomation()

# Routes
@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'services': {
            'ai_engine': 'ready',
            'security_monitor': 'ready',
            'tts_service': 'ready',
            'home_automation': 'ready'
        }
    })

@app.route('/api/ai/chat', methods=['POST'])
def ai_chat():
    data = request.json
    message = data.get('message', '')
    context = data.get('context', '')
    
    response = ai_engine.get_personality_response(message)
    return jsonify(response)

@app.route('/api/security/status', methods=['GET'])
def security_status():
    return jsonify(security_monitor.get_status())

@app.route('/api/security/alarm/activate', methods=['POST'])
def activate_alarm():
    data = request.json
    code = data.get('code')
    result = security_monitor.activate_alarm(code)
    return jsonify(result)

@app.route('/api/security/alarm/deactivate', methods=['POST'])
def deactivate_alarm():
    data = request.json
    code = data.get('code')
    result = security_monitor.deactivate_alarm(code)
    return jsonify(result)

@app.route('/api/tts/speak', methods=['POST'])
def speak():
    data = request.json
    text = data.get('text', '')
    tone = data.get('tone', 'normal')
    result = tts_service.speak(text, tone)
    return jsonify(result)

@app.route('/api/devices', methods=['GET'])
def get_devices():
    devices = home_automation.get_all_devices()
    return jsonify({'devices': devices})

@app.route('/api/devices/<device_id>/control', methods=['POST'])
def control_device(device_id):
    data = request.json
    action = data.get('action')
    params = data.get('params', {})
    result = home_automation.control_device(device_id, action, params)
    return jsonify(result)

if __name__ == '__main__':
    print("🐍 J.A.R.V.I.S. Python Services started")
    app.run(host='0.0.0.0', port=8000, debug=True)