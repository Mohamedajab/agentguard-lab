from streamlit.testing.v1 import AppTest


def test_study_dashboard():
    app = AppTest.from_file("../study_dashboard.py").run(timeout=20)
    assert not app.exception
