"""The TypeScript token function (api/) must understand the cookies Flask signs.

Python signs real Flask session cookies, writes them to a fixtures file, and runs the Node tests in api/_lib.
"""
import json
import os
import shutil
import subprocess
import sys
import time
import zlib

import pytest
from flask import Flask
from flask.sessions import SecureCookieSessionInterface

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECRET = "test-secret-for-node-checks"

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")


def _serializer(secret=SECRET):
    app = Flask(__name__)
    app.secret_key = secret
    return SecureCookieSessionInterface().get_signing_serializer(app)


def _fixtures():
    serializer = _serializer()
    now = int(time.time())
    # one cookie big enough that Flask compresses it (the value starts with a dot)
    compressed = serializer.dumps({"user_id": 7, "padding": "x" * 2000})
    assert compressed.startswith(".")
    valid = serializer.dumps({"user_id": 7})
    last = valid[-1]
    tampered = valid[:-1] + ("A" if last != "A" else "B")
    real_time = time.time
    try:
        import itsdangerous.timed as timed
        timed.time.time = lambda: real_time() - 2 * 86400
        old = serializer.dumps({"user_id": 7})
    finally:
        timed.time.time = real_time
    return {"secret": SECRET, "now": now, "valid": valid, "compressed": compressed, "tampered": tampered,
            "old": old, "anonymous": serializer.dumps({})}


def test_node_accepts_flask_cookies_and_rejects_bad_ones(tmp_path):
    path = tmp_path / "fixtures.json"
    path.write_text(json.dumps(_fixtures()))
    result = subprocess.run(["node", "--test", "api/_lib/"], cwd=ROOT, capture_output=True, text=True,
                            env={**os.environ, "FIXTURES": str(path)})
    assert result.returncode == 0, result.stdout[-3000:] + result.stderr[-1500:]
