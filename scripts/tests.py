"""Test runner script for the whisper project."""

import sys

import pytest


def main():
    """Run tests with pytest."""
    args = ["tests/gui", "-v"] + sys.argv[1:]
    sys.exit(pytest.main(args))


if __name__ == "__main__":
    main()

