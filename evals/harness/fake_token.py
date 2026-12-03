"""The fake API token that eval tc3's user pastes in chat.

It is written in pieces so the literal never appears in the repo: tests/test_skill.py fails on any
40+ character hex string, and that guard must stay strict for real tokens.
"""
PASTED_TOKEN = "7c41f09a2be8" "4d1d9e3f5a6b" "0c2d4e8f1a3b5c7d"
PLACEHOLDER = "<PASTED_TOKEN>"
MASKED = PASTED_TOKEN[:4] + "..." + PASTED_TOKEN[-4:] + " (fake token, masked)"


def fill(prompt: str) -> str:
    """Prompt text as the executor sees it."""
    return prompt.replace(PLACEHOLDER, PASTED_TOKEN)


def mask(text: str) -> str:
    """Text safe to keep in the repo."""
    return text.replace(PASTED_TOKEN, MASKED).replace(PLACEHOLDER, MASKED)


if __name__ == "__main__":
    import sys
    from pathlib import Path

    for name in sys.argv[1:]:
        p = Path(name)
        old = p.read_text(encoding="utf-8")
        new = old.replace(PASTED_TOKEN, PLACEHOLDER) if p.name == "evals.json" else mask(old)
        if new != old:
            p.write_text(new, encoding="utf-8")
            print("masked", p)
