import argparse, json
from pathlib import Path
from .manager import UnderwritingManager

def main():
    p = argparse.ArgumentParser(description="Multi-Agent Loan Underwriting System")
    p.add_argument("--input", help="JSON application file")
    p.add_argument("--text", help="Simple text application")
    p.add_argument("--trace", action="store_true")
    args = p.parse_args()
    if bool(args.input) == bool(args.text): p.error("Provide exactly one of --input or --text.")
    app = json.loads(Path(args.input).read_text(encoding="utf-8")) if args.input else args.text
    root = Path(__file__).resolve().parents[1]
    result = UnderwritingManager(root / "data" / "prior_records.json").evaluate(app).to_dict()
    if not args.trace: result.pop("trace")
    print(json.dumps(result, indent=2))
if __name__ == "__main__": main()
