from __future__ import annotations

from pathlib import Path

import pytest

from document_grepper.logging_store import reset_logger
from document_grepper.paths import set_data_dir


@pytest.fixture
def data_home(tmp_path: Path):
    set_data_dir(tmp_path / "data")
    reset_logger()
    yield tmp_path / "data"
    reset_logger()
    set_data_dir(None)
