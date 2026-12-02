"""
Entry-point launcher for the Flask backend.
Run from the project root:  python run.py
"""
import sys, os

# Make sure the project root is on the Python path
sys.path.insert(0, os.path.dirname(__file__))

from backend.app import create_app

if __name__ == '__main__':
    app = create_app()
    port = int(os.environ.get('PORT', 5000))
    print(f"\n{'='*60}")
    print(f"  PRJ_131 - Faculty Upgradation Platform")
    print(f"  Backend API running at http://localhost:{port}")
    print(f"  Health check: http://localhost:{port}/api/health")
    print(f"{'='*60}\n")
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)
