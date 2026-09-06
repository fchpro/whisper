#!/usr/bin/env python
"""Build script to package the Whisper GUI app to .exe using PyInstaller."""

import argparse
import subprocess
import sys
from pathlib import Path

from loguru import logger


def create_icon(icon_path: Path) -> None:
    """Create a simple microphone icon for the app."""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        logger.warning("Pillow not installed, skipping icon generation")
        return

    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Colors
    primary = (88, 166, 255)  # Blue
    secondary = (60, 120, 200)

    # Draw microphone body (rounded rectangle)
    mic_width = 80
    mic_height = 120
    mic_left = (size - mic_width) // 2
    mic_top = 40
    draw.rounded_rectangle(
        [mic_left, mic_top, mic_left + mic_width, mic_top + mic_height],
        radius=40,
        fill=primary,
    )

    # Draw microphone stand (arc)
    stand_top = mic_top + mic_height - 30
    stand_width = 120
    stand_left = (size - stand_width) // 2
    draw.arc(
        [stand_left, stand_top, stand_left + stand_width, stand_top + 80],
        start=0,
        end=180,
        fill=secondary,
        width=8,
    )

    # Draw stand pole
    pole_x = size // 2
    draw.line(
        [(pole_x, stand_top + 80), (pole_x, stand_top + 110)],
        fill=secondary,
        width=8,
    )

    # Draw base
    base_width = 60
    draw.line(
        [(pole_x - base_width // 2, stand_top + 110), (pole_x + base_width // 2, stand_top + 110)],
        fill=secondary,
        width=8,
    )

    # Save as ICO
    img.save(icon_path, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    logger.info(f"Icon created: {icon_path}")


def build(dev_mode: bool = False) -> int:
    """Build the application using PyInstaller."""
    root_dir = Path(__file__).parent.parent
    icon_path = root_dir / "scripts" / "whisper.ico"
    
    # Create icon if it doesn't exist
    if not icon_path.exists():
        logger.info("Creating app icon...")
        create_icon(icon_path)

    # PyInstaller command (using uv)
    cmd = [
        "uv",
        "run",
        "pyinstaller",
        "--name=WhisperGUI",
        "--onefile",
        f"--distpath={root_dir / 'dist'}",
        f"--workpath={root_dir / 'build'}",
        f"--specpath={root_dir / 'build'}",
        # Include data files
        f"--add-data={root_dir / 'whisper' / 'assets'};whisper/assets",
        f"--add-data={root_dir / 'src' / 'gui' / 'resources'};src/gui/resources",
        # Hidden imports for torch and other dependencies
        "--hidden-import=torch",
        "--hidden-import=tiktoken",
        "--hidden-import=tiktoken_ext",
        "--hidden-import=tiktoken_ext.openai_public",
        "--hidden-import=numba",
        "--hidden-import=sounddevice",
        "--hidden-import=keyboard",
        "--collect-all=tiktoken",
        "--collect-all=tiktoken_ext",
    ]

    # Add icon if it exists
    if icon_path.exists():
        cmd.append(f"--icon={icon_path}")

    # Console mode based on dev/prod
    if dev_mode:
        cmd.append("--console")
        logger.info("Building in DEV mode (with console)")
    else:
        cmd.append("--windowed")
        logger.info("Building in PROD mode (without console)")

    # Entry point
    cmd.append(str(root_dir / "run_gui.py"))

    logger.info(f"Running PyInstaller...")
    logger.debug(f"Command: {' '.join(str(c) for c in cmd)}")

    result = subprocess.run(cmd, cwd=root_dir)
    
    if result.returncode == 0:
        logger.success(f"Build complete! Output: {root_dir / 'dist' / 'WhisperGUI.exe'}")
    else:
        logger.error("Build failed!")
    
    return result.returncode


def main() -> None:
    """Entry point for the build script."""
    parser = argparse.ArgumentParser(description="Build Whisper GUI as executable")
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--prod",
        action="store_true",
        help="Production build (no console window)",
    )
    group.add_argument(
        "--dev",
        action="store_true",
        help="Development build (with console window)",
    )
    
    args = parser.parse_args()
    
    # Default to prod if neither specified
    dev_mode = args.dev
    
    sys.exit(build(dev_mode=dev_mode))


if __name__ == "__main__":
    main()

