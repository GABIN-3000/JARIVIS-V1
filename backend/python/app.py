# Flask API Server OMEGA - J.A.R.V.I.S.

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
import os
from datetime import datetime
from pathlib import Path

load_dotenv()

app = Flask(__name__, static_folder=str(Path(__file__).parent / "static"))
CORS(app)

from ai_engine import AIEngine
from security_monitor import SecurityMonitor
from tts_service import TTSService
from home_automation import HomeAutomation

ai_engine = AIEngine()
security_monitor = SecurityMonitor()
tts_service = TTSService()
home_automation = HomeAutomation()
omega = None


def init_omega(orchestrator):
    global omega
    omega = orchestrator
    ai_engine.set_orchestrator(orchestrator)


# ─── Core routes ───────────────────────────────────────────────

@app.route('/api/health', methods=['GET'])
@app.route('/health', methods=['GET'])
def health():
    maint = omega.terminal._maintenance if omega else False
    return jsonify({
        'status': 'maintenance' if maint else 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': omega.VERSION if omega else '1.0.0',
        'features': omega.FEATURE_COUNT if omega else 0,
        'services': {
            'ai_engine': 'ready',
            'security_monitor': 'ready',
            'tts_service': 'ready',
            'home_automation': 'ready',
            'omega': 'ready' if omega else 'pending',
        }
    })


@app.route('/dashboard')
def dashboard():
    return send_from_directory(app.static_folder, 'dashboard.html')


@app.route('/api/openapi.json')
def openapi():
    return jsonify({
        'openapi': '3.0.0',
        'info': {'title': 'JARVIS OMEGA MEGA API', 'version': '3.0.0'},
        'paths': {
            '/api/omega/status': {'get': {'summary': 'Full system status'}},
            '/api/omega/features': {'get': {'summary': '2000+ features registry'}},
            '/api/omega/feature/<id>/execute': {'post': {'summary': 'Execute any feature'}},
            '/api/tenants': {'get': {'summary': 'List tenants (foyers)'}},
            '/api/ai/chat': {'post': {'summary': 'AI chat'}},
        }
    })


# ─── OMEGA routes ──────────────────────────────────────────────

@app.route('/api/omega/status', methods=['GET'])
def omega_status():
    if not omega:
        return jsonify({'error': 'OMEGA not initialized'}), 503
    return jsonify(omega.get_full_status())


@app.route('/api/omega/features', methods=['GET'])
def omega_features():
    if not omega:
        return jsonify({'error': 'OMEGA not initialized'}), 503
    q = request.args.get('q')
    category = request.args.get('category')
    limit = request.args.get('limit', 100, type=int)
    offset = request.args.get('offset', 0, type=int)
    if q:
        items = omega.search_features(q, limit)
    else:
        items = omega.get_feature_registry(category, limit, offset)
    return jsonify({
        'count': omega.FEATURE_COUNT,
        'categories': omega.registry.categories(),
        'returned': len(items),
        'offset': offset,
        'features': items,
    })


@app.route('/api/omega/feature/<int:feature_id>/execute', methods=['POST'])
def omega_execute_feature(feature_id):
    if not omega:
        return jsonify({'error': 'OMEGA not initialized'}), 503
    data = request.json or {}
    tenant_id = data.get('tenant_id') or request.headers.get('X-Tenant-ID')
    params = data.get('params', {})
    return jsonify(omega.execute_feature(feature_id, params, tenant_id))


@app.route('/api/omega/feature/search', methods=['GET'])
def omega_feature_search():
    if not omega:
        return jsonify({'error': 'OMEGA not initialized'}), 503
    q = request.args.get('q', '')
    limit = request.args.get('limit', 30, type=int)
    return jsonify({'results': omega.search_features(q, limit)})


# ─── Multi-tenant (foyers) ─────────────────────────────────────

@app.route('/api/tenants', methods=['GET'])
def list_tenants():
    if not omega:
        return jsonify({'tenants': []})
    return jsonify({'tenants': omega.tenants.list_tenants()})


@app.route('/api/tenants', methods=['POST'])
def create_tenant():
    if not omega:
        return jsonify({'error': 'OMEGA not initialized'}), 503
    data = request.json or {}
    tenant = omega.tenants.create_tenant(
        name=data.get('name', 'Nouveau Foyer'),
        slug=data.get('slug', f"home-{int(__import__('time').time())}"),
        timezone=data.get('timezone', 'Europe/Paris'),
        admin_email=data.get('admin_email', ''),
    )
    return jsonify(tenant), 201


@app.route('/api/tenants/<tenant_id>', methods=['GET'])
def get_tenant(tenant_id):
    if not omega:
        return jsonify({'error': 'OMEGA not initialized'}), 503
    ctx = omega.tenants.get_tenant_context(tenant_id)
    return jsonify(ctx)


@app.route('/api/tenants/<tenant_id>/activate', methods=['POST'])
def activate_tenant(tenant_id):
    if not omega:
        return jsonify({'error': 'OMEGA not initialized'}), 503
    return jsonify(omega.set_tenant(tenant_id))


@app.route('/api/tenants/<tenant_id>/features/<int:feature_id>', methods=['PUT'])
def tenant_feature_toggle(tenant_id, feature_id):
    if not omega:
        return jsonify({'error': 'OMEGA not initialized'}), 503
    data = request.json or {}
    omega.tenants.set_feature_enabled(tenant_id, feature_id, data.get('enabled', True))
    return jsonify({'tenant_id': tenant_id, 'feature_id': feature_id, 'enabled': data.get('enabled', True)})


@app.route('/api/omega/how-it-works', methods=['GET'])
def how_it_works():
    return jsonify({
        'architecture': {
            'orchestrator': 'OmegaOrchestrator — cerveau central',
            'subsystems': ['SENTINEL', 'NETWATCH', 'POWERGRID', 'EYECORE', 'VOX', 'OMEGA_AI', 'HOMEMIND', 'BLUELINK', 'TERMINAL', 'DASHBOARD', 'INTEGRATIONS', 'DEVOPS', 'WOW', 'MEGA_EXECUTOR'],
            'features_total': omega.FEATURE_COUNT if omega else 2129,
            'database': 'SQLite (events, tenants, config)',
        },
        'multi_tenant': {
            'description': 'Chaque foyer (tenant) a ses propres users, config et features activables',
            'default_tenant': 'maison-principale',
            'header': 'X-Tenant-ID pour cibler un foyer dans les API',
        },
        'feature_execution': {
            'native': 'Si la feature a une méthode Python dédiée, exécution réelle',
            'mega': 'Sinon exécution simulée via MEGA_EXECUTOR (log + event)',
            'endpoint': 'POST /api/omega/feature/{id}/execute',
        },
        'startup': 'Double-clic START_JARVIS.bat ou python jarvis_launcher.py',
    })


@app.route('/api/omega/timeline', methods=['GET'])
def omega_timeline():
    limit = request.args.get('limit', 50, type=int)
    subsystem = request.args.get('subsystem')
    if not omega:
        return jsonify({'timeline': []})
    events = omega.store.get_timeline(subsystem, limit)
    return jsonify({'timeline': events})


@app.route('/api/omega/bootstrap', methods=['POST'])
def omega_bootstrap():
    if not omega:
        return jsonify({'error': 'OMEGA not initialized'}), 503
    return jsonify(omega.bootstrap_demo())


@app.route('/api/omega/sentinel/<action>', methods=['POST'])
def omega_sentinel(action):
    if not omega:
        return jsonify({'error': 'OMEGA not initialized'}), 503
    data = request.json or {}
    methods = {
        'arm': lambda: omega.sentinel.arm(),
        'disarm': lambda: omega.sentinel.disarm(data.get('code', '')),
        'panic': lambda: omega.sentinel.voice_panic(data.get('phrase', 'code rouge')),
        'score': lambda: omega.sentinel.get_daily_security_score(),
        'vacation': lambda: omega.sentinel.set_vacation_partial_mode(data.get('enabled', True)),
        'fire': lambda: omega.sentinel.fire_emergency_protocol(data.get('location', 'HOME')),
        'timeline': lambda: omega.sentinel.get_event_timeline(),
    }
    if action not in methods:
        return jsonify({'error': f'Unknown action: {action}'}), 404
    return jsonify(methods[action]())


@app.route('/api/omega/homemind/scene/<name>', methods=['POST'])
def omega_scene(name):
    if not omega:
        return jsonify({'error': 'OMEGA not initialized'}), 503
    scenes = {
        'cinema': omega.homemind.scene_cinema,
        'wake': omega.homemind.scene_wake_up,
        'child_sleep': omega.homemind.scene_child_sleep,
        'party': omega.homemind.scene_party,
        'work': omega.homemind.scene_work,
        'sport': omega.homemind.scene_sport,
        'departure': omega.homemind.routine_departure,
        'arrival': omega.homemind.routine_arrival,
    }
    if name not in scenes:
        return jsonify({'error': f'Unknown scene: {name}'}), 404
    return jsonify(scenes[name]())


@app.route('/api/omega/powergrid/report', methods=['GET'])
def omega_energy():
    if not omega:
        return jsonify({'error': 'OMEGA not initialized'}), 503
    return jsonify({
        'bill': omega.powergrid.predict_monthly_bill(),
        'eco_score': omega.powergrid.daily_eco_score(),
        'cost_hour': omega.powergrid.cost_per_hour_live(),
        'recommendations': omega.powergrid.savings_recommendations(),
    })


@app.route('/api/omega/netwatch/scan', methods=['POST'])
def omega_network_scan():
    if not omega:
        return jsonify({'error': 'OMEGA not initialized'}), 503
    return jsonify({
        'speed_test': omega.netwatch.run_speed_test(),
        'vuln_scan': omega.netwatch.vulnerability_scan(),
        'map': omega.netwatch.get_network_map_3d(),
    })


@app.route('/api/omega/vox/command', methods=['POST'])
def omega_voice():
    data = request.json or {}
    text = data.get('text', '')
    if not omega:
        return jsonify(ai_engine.get_personality_response(text))
    if omega.vox.check_wake_word(text):
        text = text.replace(omega.vox._wake_word, '').strip()
    conv = omega.vox.process_conversation(text)
    ai_resp = ai_engine.get_personality_response(text)
    return jsonify({**conv, 'ai': ai_resp})


@app.route('/api/omega/ai/briefing', methods=['GET'])
def omega_briefing():
    return jsonify(ai_engine.morning_briefing())


@app.route('/api/omega/ai/chat', methods=['POST'])
def omega_ai_chat():
    data = request.json or {}
    message = data.get('message', '')
    context = data.get('context', '')
    return jsonify(ai_engine.get_personality_response(message, context))


@app.route('/api/omega/doctor', methods=['GET'])
def omega_doctor():
    if not omega:
        return jsonify({'status': 'omega_not_ready'})
    return jsonify(omega.terminal.doctor())


# ─── Legacy routes ─────────────────────────────────────────────

@app.route('/api/ai/chat', methods=['POST'])
def ai_chat():
    data = request.json or {}
    message = data.get('message', '')
    context = data.get('context', '')
    return jsonify(ai_engine.get_personality_response(message, context))


@app.route('/api/security/status', methods=['GET'])
def security_status():
    base = security_monitor.get_status()
    if omega:
        base['omega'] = omega.sentinel.get_status()
    return jsonify(base)


@app.route('/api/security/alarm/activate', methods=['POST'])
def activate_alarm():
    data = request.json or {}
    code = data.get('code')
    result = security_monitor.activate_alarm(code)
    if omega:
        omega.sentinel.arm()
    return jsonify(result)


@app.route('/api/security/alarm/deactivate', methods=['POST'])
def deactivate_alarm():
    data = request.json or {}
    code = data.get('code')
    result = security_monitor.deactivate_alarm(code)
    if omega:
        omega.sentinel.disarm(code or '')
    return jsonify(result)


@app.route('/api/tts/speak', methods=['POST'])
def speak():
    data = request.json or {}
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
    data = request.json or {}
    action = data.get('action')
    params = data.get('params', {})
    result = home_automation.control_device(device_id, action, params)
    return jsonify(result)


if __name__ == '__main__':
    from systems import get_orchestrator
    init_omega(get_orchestrator())
    omega.bootstrap_demo()
    omega.start_scheduler()
    print("🐍 J.A.R.V.I.S. OMEGA Python Services started")
    app.run(host='0.0.0.0', port=int(os.getenv('PYTHON_PORT', 8000)), debug=True)
