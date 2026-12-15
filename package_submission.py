"""Build portable final_submission directory, ZIP, manifest and SHA-256 list."""
import hashlib
import shutil
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"final_submission"
SRC=OUT/"source"
FILES=["app.py","ops.py","analyze.py","make_pdf.py","capture_screenshots.py","build_live_demo.py","verify_live_demo.py","docs/index.html","docs/data.json","requirements.txt","requirements-dev.txt","pytest.ini","README.md","DEMO_WALKTHROUGH.md","PROMPT_HISTORY.md","PROMPT_HISTORY_ORIGINAL.md","UPGRADE_MASTER_PROMPT.md","VERIFICATION_REPORT.md","CHANGELOG_UPGRADE.md","BharatTrip_Refund_Data.xlsx","tests/test_ops.py","tests/test_app.py","analysis_outputs/metrics.json","analysis_outputs/monthly_metrics.csv","analysis_outputs/canonical_cases.csv","analysis_outputs/trace.md"]
TOP=["README.md","PROMPT_HISTORY.md","PROMPT_HISTORY_ORIGINAL.md","UPGRADE_MASTER_PROMPT.md","FINAL_SUBMISSION_EMAIL.md","VERIFICATION_REPORT.md","CHANGELOG_UPGRADE.md","DEMO_WALKTHROUGH.md"]

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    return h.hexdigest()

def main():
    OUT.mkdir(exist_ok=True)
    if SRC.exists():
        if not SRC.resolve().is_relative_to(OUT.resolve()):
            raise RuntimeError("Refusing to clear source outside final_submission")
        shutil.rmtree(SRC)
    SRC.mkdir(exist_ok=True)
    for rel in FILES:
        dest=SRC/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/rel,dest)
    for rel in TOP:shutil.copy2(ROOT/rel,OUT/rel)
    zpath=OUT/"BharatTrip_AI_Operations_Updated_Submission.zip"
    with zipfile.ZipFile(zpath,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for file in sorted(SRC.rglob("*")):
            if file.is_file():z.write(file,Path("source")/file.relative_to(SRC))
        for file in sorted((OUT/"screenshots").glob("*.png")):z.write(file,Path("screenshots")/file.name)
    deliverables=[p for p in OUT.rglob("*") if p.is_file() and p.name not in {"SHA256SUMS.txt","FILE_MANIFEST.md"}]
    lines=["# Final file manifest","","All paths are relative to `final_submission/`. The ZIP contains `source/` and screenshots; the top-level PDF and email draft are separate deliverables.",""]
    lines += [f"- `{p.relative_to(OUT).as_posix()}` ({p.stat().st_size:,} bytes)" for p in sorted(deliverables)]
    (OUT/"FILE_MANIFEST.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    sums=[f"{sha(p)}  {p.relative_to(OUT).as_posix()}" for p in sorted(deliverables+[OUT/"FILE_MANIFEST.md"])]
    (OUT/"SHA256SUMS.txt").write_text("\n".join(sums)+"\n",encoding="utf-8")
    print(f"Packaged {len(deliverables)} files; ZIP {zpath.stat().st_size:,} bytes")
    print(f"PDF SHA-256 {sha(OUT/'BharatTrip_AI_Operations_Updated_WriteUp.pdf')}")
    print(f"ZIP SHA-256 {sha(zpath)}")

if __name__=="__main__":main()
