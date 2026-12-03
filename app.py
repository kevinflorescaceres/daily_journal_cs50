import os

from flask import Flask, redirect, url_for
from entries import bp as entries_bp
from db import ensure_schema, init_app

# JOURNAL_INSTANCE_PATH lets the container keep the database on a mounted volume.
app = Flask(__name__, instance_path=os.environ.get('JOURNAL_INSTANCE_PATH'))
app.config.from_mapping(
    SECRET_KEY=os.environ.get('SECRET_KEY', 'dev'),
    DATABASE=os.path.join(app.instance_path, 'journal.db'),
)

try:
    os.makedirs(app.instance_path)
except OSError:
    pass

init_app(app)
ensure_schema(app)
app.register_blueprint(entries_bp)

@app.route('/')
def root():
    return redirect(url_for('entries.home'))

@app.route('/up')
def up():
    return 'ok'

if __name__ == '__main__':
    app.run(debug=True)
