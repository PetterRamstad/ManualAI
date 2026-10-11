from fastapi import HTTPException
import pytest

from app.core import security
from app.core.config import Settings


def test_api_key_is_optional_in_development(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        security,
        "get_settings",
        lambda: Settings(environment="development", api_key=None),
    )

    assert security.require_api_key(x_api_key=None) is None


def test_api_key_fails_closed_in_production_when_unconfigured(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        security,
        "get_settings",
        lambda: Settings(environment="production", api_key=None),
    )

    with pytest.raises(HTTPException) as error:
        security.require_api_key(x_api_key=None)

    assert error.value.status_code == 503


def test_api_key_rejects_missing_or_invalid_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        security,
        "get_settings",
        lambda: Settings(environment="test", api_key="expected"),
    )

    with pytest.raises(HTTPException) as error:
        security.require_api_key(x_api_key="wrong")

    assert error.value.status_code == 401
