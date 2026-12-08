import io
import re
import tokenize

from scripts.build_session import ROOT

MODEL_ID = re.compile(r"^[\"'](openai|anthropic|google|google-ai|mistral|groq|together)/[\w.-]+[\"']$")
ALLOWED = {"app/refund_agent/config.py"}


def test_model_ids_live_only_in_config():
    hits = []
    for path in [*(ROOT / "app").rglob("*.py"), *(ROOT / "modules").rglob("*.py")]:
        rel = path.relative_to(ROOT).as_posix()
        if rel in ALLOWED:
            continue
        for tok in tokenize.generate_tokens(io.StringIO(path.read_text()).readline):
            if tok.type == tokenize.STRING and MODEL_ID.match(tok.string):
                hits.append(f"{rel}:{tok.start[0]} {tok.string}")
    assert not hits, "model ids belong in .env / app/refund_agent/config.py:\n" + "\n".join(hits)
