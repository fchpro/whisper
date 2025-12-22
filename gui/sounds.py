"""Audio notification sounds for Whisper GUI."""

import threading
import time
from loguru import logger


def _play_beeps(beeps: list[tuple[int, int]]):
    """Play a sequence of beeps.
    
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


def play_start_recording():
    """Play sound indicating recording has started."""
    # Mid-range beeps - ascending
    t = threading.Thread(
        target=_play_beeps,
        args=([(600, 200), (750, 200)],),
    )
    t.start()


def play_stop_recording():
    """Play sound indicating recording has stopped."""
    # Mid-range beep
    t = threading.Thread(
        target=_play_beeps,
        args=([(550, 250)],),
    )
    t.start()


def play_transcription_complete():
    """Play sound indicating transcription is complete."""
    # Mid-range rising tone
    t = threading.Thread(
        target=_play_beeps,
        args=([(500, 150), (650, 150), (800, 200)],),
    )
    t.start()
