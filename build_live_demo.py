"""Build a read-only static mirror for GitHub Pages from the same analysis function."""
import json
from pathlib import Path

from ops import analyze, SNAPSHOT

ROOT = Path(__file__).resolve().parent


def main():
    cases, monthly, summary, _ = analyze()
    out = ROOT / "docs"
    out.mkdir(exist_ok=True)
    data = {
        "snapshot": str(SNAPSHOT.date()),
        "summary": summary,
        "monthly": json.loads(monthly.to_json(orient="records")),
        "cases": json.loads(cases.to_json(orient="records", date_format="iso")),
    }
    (out / "data.json").write_text(json.dumps(data, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built {len(data['cases'])} case snapshots for static demo")


if __name__ == "__main__":
    main()
