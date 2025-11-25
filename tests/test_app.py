from streamlit.testing.v1 import AppTest


def test_app_retrieval_and_refusal(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    app = AppTest.from_file("app.py").run(timeout=25)
    assert not app.exception
    # Dismiss welcome dialog if present
    if app.button:
        for btn in list(app.button):
            label = (btn.label or "").lower()
            if "got it" in label or "continue" in label:
                btn.click().run()
                break
    app.toggle[0].set_value(True).run()
    app.text_area[0].input("How does FIPS 199 define confidentiality?")
    # Primary submit is the form button labeled Find supporting evidence
    submit = next(b for b in app.button if "Find supporting evidence" in (b.label or ""))
    submit.click().run()
    assert not app.exception
    assert any("Retrieval-only" in s.value and "#E6F4F1" in s.value for s in app.markdown)
    app.text_area[0].input("What is the recipe for chocolate cake?")
    submit = next(b for b in app.button if "Find supporting evidence" in (b.label or ""))
    submit.click().run()
    assert not app.exception
    assert any("Not found in the documents." in s.value and "#E8EEF5" in s.value for s in app.markdown)
