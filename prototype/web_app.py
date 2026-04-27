#!/usr/bin/env python3
"""
Web interface for FNOL Claims Processing Agent
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import json
import os
from fnol_agent import FNOLAgent

app = Flask(__name__)
CORS(app)

# Initialize agent
config_path = os.path.join(os.path.dirname(__file__), "config.json")
agent = FNOLAgent(config_path)


@app.route('/')
def index():
    """Serve the main UI"""
    return render_template('index.html')


@app.route('/dashboard')
def dashboard():
    """Serve the operational dashboard"""
    return render_template('dashboard.html')


@app.route('/api/process_fnol', methods=['POST'])
def process_fnol():
    """
    Process FNOL submission
    Expects JSON: {source, raw_text, claimant_id}
    """
    try:
        data = request.get_json()

        source = data.get('source', 'WEB_FORM')
        raw_text = data.get('raw_text', '')
        claimant_id = data.get('claimant_id', 'CLM-001')

        # Process claim
        result = agent.process_fnol(source, raw_text, claimant_id)

        return jsonify({
            'success': True,
            'result': result
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/audit_logs', methods=['GET'])
def get_audit_logs():
    """Retrieve all audit logs"""
    try:
        logs = agent.get_audit_logs()
        return jsonify({
            'success': True,
            'logs': logs
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/config', methods=['GET'])
def get_config():
    """Retrieve current configuration"""
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        return jsonify({
            'success': True,
            'config': config
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/dashboard_stats', methods=['GET'])
def get_dashboard_stats():
    """Get all dashboard statistics"""
    try:
        store = agent.get_claim_store()

        # Get all metrics
        stats = {
            'state_counts': store.get_state_counts(),
            'escalation_breakdown': store.get_escalation_breakdown(hours=1),
            'sla_metrics': store.get_sla_metrics(),
            'processing_times': store.get_processing_time_percentiles(),
            'adjuster_workload': store.get_adjuster_workload(agent.crm_service.ADJUSTERS),
            'api_health': store.get_api_health(minutes=5),
            'nlp_confidence_avg': store.get_nlp_confidence_avg(hours=1),
            'total_claims': len(store.get_all_claims()),
            'timestamp': agent.audit_log.logs[-1]['timestamp'] if agent.audit_log.logs else None
        }

        return jsonify({
            'success': True,
            'stats': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/claim/<claim_id>', methods=['GET'])
def get_claim_details(claim_id):
    """Get detailed information for a specific claim"""
    try:
        store = agent.get_claim_store()
        claim = store.get_claim(claim_id)

        if not claim:
            return jsonify({
                'success': False,
                'error': 'Claim not found'
            }), 404

        return jsonify({
            'success': True,
            'claim': claim
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    print("Starting FNOL Claims Processing Agent Web Interface")
    print("Open http://localhost:5000 in your browser")
    app.run(debug=True, host='0.0.0.0', port=5000)
