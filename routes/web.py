"""Web page routes (HTML)."""
from flask import Blueprint, render_template

bp = Blueprint('web', __name__)


@bp.route('/')
def index():
    return render_template('index.html')


@bp.route('/tree')
def tree():
    return render_template('tree.html')


@bp.route('/people')
def people():
    return render_template('people.html')


@bp.route('/add')
def add_person():
    return render_template('add_person.html')
