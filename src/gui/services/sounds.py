"""Audio notification sounds for Whisper GUI."""

from __future__ import annotations

import platform
import threading
import time

from loguru import logger


def _play_beeps_windows(beeps: list[tuple[int, int]]) -> None:
    """Play a sequence of beeps on Windows.
    
    Args:
        beeps: List of (frequency, duration_ms) tuples
    """
    try:
        import winsound
        logger.debug(f"Playing {len(beeps)} beeps")
        for freq, duration in beeps:
            winsound.Beep(freq, duration)
            time.sleep(0.02)  # Small gap between beeps
        logger.debug("Beeps complete")
    except Exception as e:
        logger.warning(f"Could not play sound: {e}")


def _play_beeps(beeps: list[tuple[int, int]]) -> None:
    """Play a sequence of beeps (cross-platform).
    
    Args:
        beeps: List of (frequency, duration_ms) tuples
    """
    if platform.system() == "Windows":
        _play_beeps_windows(beeps)
    else:
        # On non-Windows, just log (could add pygame/simpleaudio support later)
        logger.debug(f"Sound notification (non-Windows): {len(beeps)} beeps")


def play_start_recording() -> None:
    """Play sound indicating recording has started."""
    # Mid-range beeps - ascending
    t = threading.Thread(
        target=_play_beeps,
        args=([(600, 200), (750, 200)],),
        daemon=True,
    )
    t.start()


def play_stop_recording() -> None:
    """Play sound indicating recording has stopped."""
    # Mid-range beep
    t = threading.Thread(
        target=_play_beeps,
        args=([(550, 250)],),
        daemon=True,
    )
    t.start()


def play_transcription_complete() -> None:
    """Play sound indicating transcription is complete."""
    # Mid-range rising tone
    t = threading.Thread(
        target=_play_beeps,
        args=([(500, 150), (650, 150), (800, 200)],),
        daemon=True,
    )
    t.start()

