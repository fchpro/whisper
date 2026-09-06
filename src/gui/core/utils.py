"""Utility functions for Whisper GUI."""

from __future__ import annotations

import platform
from pathlib import Path

from loguru import logger


def get_weights_dir() -> Path | None:
    """Get the local weights directory.
    
    Returns:
        Path to weights directory if it exists, None otherwise.
    """
    # Get the project root (parent of src/gui folder)
    gui_dir = Path(__file__).parent
    src_dir = gui_dir.parent
    project_root = src_dir.parent.parent  # src/gui -> src -> project root
    weights_dir = project_root / "weights"
    
    if weights_dir.exists():
        return weights_dir
    
    # Fallback to default cache location
    return None


def get_local_model_path(model_name: str) -> str | None:
    """Get path to local model file if it exists.
    
    Args:
        model_name: Name of the model (e.g., "turbo", "base.en")
    
    Returns:
        Full path to the model file, or None if not found locally.
    """
    weights_dir = get_weights_dir()
    if not weights_dir:
        return None
    
    # Handle model name variations
    filename_map = {
        "turbo": "large-v3-turbo.pt",
        "large": "large-v3.pt",
    }
    
    filename = filename_map.get(model_name, f"{model_name}.pt")
    model_path = weights_dir / filename
    
    if model_path.exists():
        logger.info(f"Using local model: {model_path}")
        return str(model_path)
    
    return None


def get_cpu_name() -> str:
    """Get the CPU name/model.
    
    Returns:
        Human-readable CPU name.
    """
    try:
        if platform.system() == "Windows":
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
            )
            cpu_name = winreg.QueryValueEx(key, "ProcessorNameString")[0]
            winreg.CloseKey(key)
            return cpu_name.strip()
        else:
            # Linux/Mac fallback
            return platform.processor() or "CPU"
    except Exception as e:
        logger.warning(f"Could not get CPU name: {e}")
        return "CPU"


def get_gpu_name() -> str | None:
    """Get the GPU name if CUDA is available.
    
    Returns:
        GPU name string, or None if no GPU available.
    """
    try:
        import torch
        if torch.cuda.is_available():
            return torch.cuda.get_device_name(0)
    except ImportError:
        pass
    except Exception as e:
        logger.warning(f"Could not get GPU name: {e}")
    return None


def get_available_devices() -> list[tuple[str, str]]:
    """Get list of available compute devices with display names.
    
    Returns:
        List of (display_name, device_id) tuples.
        GPU is listed first if available.
    """
    devices: list[tuple[str, str]] = []
    
    gpu_name = get_gpu_name()
    if gpu_name:
        devices.append((f"GPU: {gpu_name}", "cuda"))
    
    cpu_name = get_cpu_name()
    devices.append((f"CPU: {cpu_name}", "cpu"))
    
    return devices


def get_input_devices() -> list[tuple[str, int | None]]:
    """Get list of available audio input devices.
    
    Returns:
        List of (display_name, device_index) tuples.
        First entry is "Default" with None as index.
    """
    devices: list[tuple[str, int | None]] = [("Default", None)]
    
    try:
        import sounddevice as sd
        for i, dev in enumerate(sd.query_devices()):
            if dev["max_input_channels"] > 0:
                devices.append((dev["name"], i))
    except ImportError:
        logger.warning("sounddevice not installed, cannot list input devices")
    except Exception as e:
        logger.warning(f"Could not query input devices: {e}")
    
    return devices


def refresh_input_devices() -> list[tuple[str, int | None]]:
    """Refresh and get list of available audio input devices.
    
    This forces a rescan of audio devices, useful after device changes.
    
    Returns:
        List of (display_name, device_index) tuples.
    """
    try:
        import sounddevice as sd
        # Force refresh of device list
        sd._terminate()
        sd._initialize()
    except Exception as e:
        logger.warning(f"Could not refresh audio devices: {e}")
    
    return get_input_devices()

