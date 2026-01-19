import json
import os
import sys
from pathlib import Path
from typing import Any, Dict

LOG_PATH = Path(r"c:\Users\pc\OneDrive - Groupe ESIEA\MON DOSSIER\cv\alternance\projet\.cursor\debug.log")
FALLBACK_LOG_PATH = Path(__file__).resolve().parent.parent / "debug_fallback.log"
TEMP_LOG_PATH = Path(r"C:\Users\pc\AppData\Local\Temp\cursor_debug.log")
CWD_LOG_PATH = Path.cwd() / "debug_fallback.log"


def _log(payload: Dict[str, Any]) -> None:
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
        "location": "game/runtime.py:module",
        "message": "runtime module imported",
        "data": {},
        "timestamp": int(__import__("time").time() * 1000),
    }
)
# endregion


def ensure_pygame(run_id: str = "pre-fix") -> None:
    # region agent log
    _log(
        {
            "sessionId": "debug-session",
            "runId": run_id,
            "hypothesisId": "H1",
            "location": "game/runtime.py:ensure_pygame",
            "message": "ensure_pygame entry",
            "data": {"cwd": os.getcwd()},
            "timestamp": int(__import__("time").time() * 1000),
        }
    )
    # endregion
    # region agent log
    _log(
        {
            "sessionId": "debug-session",
            "runId": run_id,
            "hypothesisId": "H2",
            "location": "game/runtime.py:ensure_pygame",
            "message": "python runtime info",
            "data": {"executable": sys.executable, "version": sys.version.split()[0]},
            "timestamp": int(__import__("time").time() * 1000),
        }
    )
    # endregion
    # region agent log
    _log(
        {
            "sessionId": "debug-session",
            "runId": run_id,
            "hypothesisId": "H3",
            "location": "game/runtime.py:ensure_pygame",
            "message": "sys.path size",
            "data": {"pathCount": len(sys.path)},
            "timestamp": int(__import__("time").time() * 1000),
        }
    )
    # endregion
    try:
        import pygame  # noqa: F401

        # region agent log
        _log(
            {
                "sessionId": "debug-session",
                "runId": run_id,
                "hypothesisId": "H1",
                "location": "game/runtime.py:ensure_pygame",
                "message": "pygame import ok",
                "data": {},
                "timestamp": int(__import__("time").time() * 1000),
            }
        )
        # endregion
    except ModuleNotFoundError as exc:
        # region agent log
        _log(
            {
                "sessionId": "debug-session",
                "runId": run_id,
                "hypothesisId": "H1",
                "location": "game/runtime.py:ensure_pygame",
                "message": "pygame import failed",
                "data": {"error": str(exc)},
                "timestamp": int(__import__("time").time() * 1000),
            }
        )
        # endregion
        raise ModuleNotFoundError(
            "Pygame n'est pas installe pour cet interprete Python. "
            "Installe-le avec: python -m pip install pygame"
        ) from exc
