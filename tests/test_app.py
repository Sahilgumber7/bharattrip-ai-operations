from pathlib import Path
from streamlit.testing.v1 import AppTest


def test_all_main_views_load():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app.py"),default_timeout=60).run()
    assert not app.exception, [e.message for e in app.exception]
    for index in range(1,7):
        app.sidebar.radio[0].set_value(app.sidebar.radio[0].options[index]).run()
        assert not app.exception, (index,[e.message for e in app.exception])
