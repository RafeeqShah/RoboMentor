from streamlit.testing.v1 import AppTest

def test_learn_build_sample():
    a = AppTest.from_file('app.py', default_timeout=30).run()
    for label in ('Start learning', 'Build this', 'Show sample'):
        next(b for b in a.button if b.label.startswith(label)).click().run()
        assert not a.exception
