import os
import sys
import tempfile
import shutil
import pytest

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

# Isolate pytest runs from local dev database, uploads, and reports
_TEST_TMP_DIR = tempfile.mkdtemp(prefix="panoptes_pytest_")
os.environ["PANOPTES_DATA_DIR"] = _TEST_TMP_DIR
os.environ["PANOPTES_MODEL_DIR"] = os.path.join(BACKEND_DIR, "models")
_TEST_DB_PATH = os.path.join(_TEST_TMP_DIR, "test_inspections.db").replace("\\", "/")
os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_DB_PATH}"


def pytest_sessionfinish(session, exitstatus):
    shutil.rmtree(_TEST_TMP_DIR, ignore_errors=True)
