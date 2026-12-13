from streamlit.testing.v1 import AppTest

from src.config import ROOT


def test_pages():
    app = AppTest.from_file(str(ROOT / "dashboard/app.py"), default_timeout=60).run()
    assert not app.exception
    for page in app.radio[0].options:
        app.radio[0].set_value(page).run()
        assert not app.exception
        if page == "Customer Response Prediction":
            app.button[0].click().run()
            assert not app.exception and len(app.metric) == 2
