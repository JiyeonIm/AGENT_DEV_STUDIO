import json
from pathlib import Path
from tempfile import NamedTemporaryFile

DATA_DIR = Path(__file__).resolve().parent / "data"
INITIAL_PATH = DATA_DIR / "initial.json"
STATE_PATH = DATA_DIR / "state.json"


def load_data():
    """Read the working copy, or the initial data before the first change."""
    path = STATE_PATH if STATE_PATH.exists() else INITIAL_PATH
    return json.loads(path.read_text(encoding="utf-8"))


def save_data(data):
    """Replace the working file only after the full JSON has been written."""
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=DATA_DIR,
                            delete=False) as handle:
        temporary_path = Path(handle.name)
    try:
        temporary_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temporary_path.replace(STATE_PATH)
    finally:
        temporary_path.unlink(missing_ok=True)


def reset_data():
    save_data(json.loads(INITIAL_PATH.read_text(encoding="utf-8")))


if __name__ == "__main__":
    reset_data()
    print("초기 데이터로 복원했습니다.")
