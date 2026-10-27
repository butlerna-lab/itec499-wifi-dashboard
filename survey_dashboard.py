"""Convenience entry point; the complete implementation is in wifi sat.capstone."""
from pathlib import Path
import runpy

# Load the original filename without running its command-line entry point.
_code = runpy.run_path(str(Path(__file__).resolve().with_name("wifi sat.capstone")))
ROOT = _code["ROOT"]
FIELDS = _code["FIELDS"]
RATINGS = _code["RATINGS"]
clean_rows = _code["clean_rows"]
load_rows = _code["load_rows"]
summarize = _code["summarize"]
dashboard = _code["dashboard"]
main = _code["main"]

if __name__ == "__main__":
    main()
