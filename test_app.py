import importlib
import os
import sqlite3
import tempfile
import unittest


def load_app(instance_dir, secret=None):
    """Import app.py fresh, pointing its database at a temporary instance folder."""
    os.environ['JOURNAL_INSTANCE_PATH'] = instance_dir
    if secret is None:
        os.environ.pop('SECRET_KEY', None)
    else:
        os.environ['SECRET_KEY'] = secret
    import app as app_module
    return importlib.reload(app_module).app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp.name, 'journal.db')

    def tearDown(self):
        self.tmp.cleanup()
        os.environ.pop('JOURNAL_INSTANCE_PATH', None)
        os.environ.pop('SECRET_KEY', None)

    def test_up_responds_ok(self):
        app = load_app(self.tmp.name)
        response = app.test_client().get('/up')
        self.assertEqual(response.status_code, 200)

    def test_secret_key_comes_from_environment(self):
        app = load_app(self.tmp.name, secret='from-env')
        self.assertEqual(app.config['SECRET_KEY'], 'from-env')

    def test_startup_creates_schema_on_an_empty_instance(self):
        app = load_app(self.tmp.name)
        response = app.test_client().get('/entries/')
        self.assertEqual(response.status_code, 200)

    def test_startup_keeps_existing_entries(self):
        load_app(self.tmp.name)
        with sqlite3.connect(self.db_path) as db:
            db.execute("INSERT INTO entries (title, content) VALUES ('kept', 'body')")

        app = load_app(self.tmp.name)
        response = app.test_client().get('/entries/')
        self.assertIn(b'kept', response.data)


if __name__ == '__main__':
    unittest.main()
