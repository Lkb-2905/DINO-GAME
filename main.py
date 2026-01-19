import json
from pathlib import Path
import time

LOG_PATH = Path(
    r"c:\Users\pc\OneDrive - Groupe ESIEA\MON DOSSIER\cv\alternance\projet\.cursor\debug.log"
)
FALLBACK_LOG_PATH = Path(__file__).resolve().parent / "debug_fallback.log"
TEMP_LOG_PATH = Path(r"C:\Users\pc\AppData\Local\Temp\cursor_debug.log")
CWD_LOG_PATH = Path.cwd() / "debug_fallback.log"


def _log(payload: dict) -> None:
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, ensure_ascii=True) + "\n")
    except Exception:
        try:
            with FALLBACK_LOG_PATH.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(payload, ensure_ascii=True) + "\n")
        except Exception:
            try:
                with TEMP_LOG_PATH.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(payload, ensure_ascii=True) + "\n")
            except Exception:
                try:
                    with CWD_LOG_PATH.open("a", encoding="utf-8") as handle:
                        handle.write(json.dumps(payload, ensure_ascii=True) + "\n")
                except Exception:
                    pass


# region agent log
_log(
    {
        "sessionId": "debug-session",
        "runId": "pre-fix",
        "hypothesisId": "H4",
        "location": "main.py:module",
        "message": "main module imported",
        "data": {"file": __file__},
        "timestamp": int(time.time() * 1000),
    }
)
# endregion

from game.runtime import ensure_pygame


def main() -> None:
    ensure_pygame("post-fix")
    from game.scenes import App

    app = App()
    app.run()


if __name__ == "__main__":
    main()
