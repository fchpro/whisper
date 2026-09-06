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


def test_cpu_and_gpu_detection():
    """Test that CPU is always detected and GPU is detected when CUDA is available."""
    import torch
    from src.gui.core.utils import get_available_devices, get_cpu_name, get_gpu_name
    
    # CPU should always be detected
    cpu_name = get_cpu_name()
    assert cpu_name, "CPU name should not be empty"
    assert isinstance(cpu_name, str)
    
    # GPU should be detected if CUDA is available
    if torch.cuda.is_available():
        gpu_name = get_gpu_name()
        assert gpu_name, "GPU name should not be empty when CUDA is available"
        assert isinstance(gpu_name, str)
    
    # Verify get_available_devices returns correct devices
    devices = get_available_devices()
    device_ids = [d[1] for d in devices]
    
    assert "cpu" in device_ids, "CPU should always be in available devices"
    
    if torch.cuda.is_available():
        assert "cuda" in device_ids, "GPU should be in available devices when CUDA is available"
        assert len(devices) >= 2, "Should have at least CPU and GPU when CUDA is available"

