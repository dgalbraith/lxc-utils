"""Test module for lxc_utils."""

import pytest
from lxc_utils import __version__


def test_version():
    """Test that version is defined."""
    assert __version__ == "0.1.0"


def test_sample(sample_fixture):
    """Sample test using fixture."""
    assert sample_fixture == "test_data"