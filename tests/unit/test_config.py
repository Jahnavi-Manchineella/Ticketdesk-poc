"""
Unit tests for application configuration.
"""
import os

import pytest


def test_default_port():
    from app.config import Settings
    s = Settings()
    assert s.port == 8000


def test_cors_origins_list():
    from app.config import Settings
    s = Settings(cors_origins="http://a.com,http://b.com")
    assert s.cors_origins_list == ["http://a.com", "http://b.com"]


def test_single_cors_origin():
    from app.config import Settings
    s = Settings(cors_origins="http://a.com")
    assert s.cors_origins_list == ["http://a.com"]


def test_env_override(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    from importlib import reload
    import app.config as cfg_module
    reload(cfg_module)
    s = cfg_module.Settings()
    assert s.app_env == "production"
