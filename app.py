"""Flask application factory and entrypoint for ImpactScope."""

from typing import Optional

from flask import Flask, abort, render_template, request

from config import Config
from database.db import init_app as init_db_app
from models.project_model import ProjectModel
from routes.api_routes import api_bp
from routes.comparison_routes import comparison_bp
from routes.dashboard_routes import dashboard_bp
from routes.dependency_routes import dependency_bp
from routes.graph_routes import graph_bp
from routes.history_routes import history_bp
from routes.impact_routes import impact_bp
from routes.main_routes import main_bp
from routes.project_routes import project_bp
from routes.report_routes import report_bp
from routes.risk_routes import risk_bp
from routes.scan_routes import scan_bp
from routes.upload_routes import upload_bp
from utils.helpers import format_bytes, risk_badge_class
from utils.security import apply_security_headers, generate_csrf_token, validate_csrf_token


def create_app(config_object: Optional[type] = None) -> Flask:
    """Create and configure the ImpactScope Flask application."""
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(config_object or Config)

    init_db_app(app)

    # Register Jinja helpers & globals
    app.jinja_env.filters["format_bytes"] = format_bytes
    app.jinja_env.filters["risk_badge"] = risk_badge_class
    app.jinja_env.globals["csrf_token"] = generate_csrf_token

    @app.before_request
    def verify_csrf_on_mutation():
        if not app.config.get("WTF_CSRF_ENABLED", True):
            return None
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            tok = request.form.get("csrf_token") or request.headers.get("X-CSRFToken")
            if not validate_csrf_token(tok):
                abort(403)
        return None

    @app.after_request
    def _attach_sec_headers(resp):
        return apply_security_headers(resp)

    @app.context_processor
    def inject_navigation_context():
        try:
            nav_projects = ProjectModel.list_all()
        except Exception:
            nav_projects = []
        return {
            "app_name": app.config.get("APP_NAME", "ImpactScope"),
            "nav_projects": nav_projects,
        }

    # Register all 12 blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(project_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(scan_bp)
    app.register_blueprint(dependency_bp)
    app.register_blueprint(graph_bp)
    app.register_blueprint(impact_bp)
    app.register_blueprint(comparison_bp)
    app.register_blueprint(risk_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(api_bp)

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template("errors/500.html"), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=True)
