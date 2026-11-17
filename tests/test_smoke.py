"""Placeholder tests. Add real tests for framing, each operation, and concurrency."""

import importlib

import pytest


@pytest.mark.parametrize("module", ["common.protocol", "server.server", "client.client"])
def test_modules_import(module):
    importlib.import_module(module)
