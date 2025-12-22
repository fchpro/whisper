"""Tests for GUI utility functions."""

from __future__ import annotations

import pytest


def test_get_available_devices():
    """Test that device list is properly formatted."""
    from src.gui.core.utils import get_available_devices
    
    devices = get_available_devices()
    
    assert len(devices) >= 1
    
    for display_name, device_id in devices:
        assert isinstance(display_name, str)
        assert device_id in ("cuda", "cpu")
    
    device_ids = [d[1] for d in devices]
    assert "cpu" in device_ids


def test_get_input_devices():
    """Test that input device list has default entry."""
    from src.gui.core.utils import get_input_devices
    
    devices = get_input_devices()
    
    assert len(devices) >= 1
    assert devices[0] == ("Default", None)


def test_get_local_model_path_nonexistent():
    """Test local model path returns None for missing models."""
    from src.gui.core.utils import get_local_model_path
    
    result = get_local_model_path("nonexistent-model-xyz")
    assert result is None
