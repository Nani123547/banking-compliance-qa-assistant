from streamlit.testing.v1 import AppTest


def test_app_retrieval_and_refusal(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    app = AppTest.from_file("app.py").run(timeout=25)
    assert not app.exception
    app.toggle[0].set_value(True).run()
    app.text_area[0].input("How does FIPS 199 define confidentiality?")
    app.button[0].click().run()
    assert not app.exception
    assert any("Retrieval-only" in s.value for s in app.subheader)
    app.text_area[0].input("What is the recipe for chocolate cake?")
    app.button[0].click().run()
    assert not app.exception
    assert app.info[0].value == "Not found in the documents."
