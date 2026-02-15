"""AnceTree - Flask application entry point."""
import os
import time
from flask import Flask
from config import config_by_name
from models import db

def create_app(config_name=None):
    config_name = config_name or os.environ.get('FLASK_ENV', 'default')
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    db.init_app(app)

    with app.app_context():
        for attempt in range(10):
            try:
                db.create_all()
                break
            except Exception:
                if attempt == 9:
                    raise
                time.sleep(2)

    from routes import web, api
    app.register_blueprint(web.bp, url_prefix='')
    app.register_blueprint(api.bp, url_prefix='/api')

    return app


app = create_app()


@app.route('/health')
def health():
    return {'status': 'ok'}, 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=os.environ.get('FLASK_DEBUG', '0') == '1')
