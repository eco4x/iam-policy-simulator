"""Start the local Identity Lab web simulator (Python standard library only)."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from iam_simulator.webapp import main  # noqa: E402

if __name__ == "__main__":
    main()
