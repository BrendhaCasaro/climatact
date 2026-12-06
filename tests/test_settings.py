"""Testes de configuracao sem rede, sem Floci e sem segredo real."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest
from botocore.exceptions import ClientError

from climatact.settings import Settings


def _settings() -> Settings:
    return Settings(
        aws_endpoint_url="http://localhost:4566",
        aws_default_region="us-east-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",
        s3_bucket="climatact-raw",
        weatherapi_secret_id="climatact/weatherapi-key",
    )


def _erro_secret_ausente() -> ClientError:
    return ClientError(
        {"Error": {"Code": "ResourceNotFoundException", "Message": "secret ausente"}},
        "GetSecretValue",
    )


def test_secret_ausente_falha() -> None:
    client = MagicMock()
    client.get_secret_value.side_effect = _erro_secret_ausente()
    with (
        patch("climatact.settings.boto3.client", return_value=client),
        pytest.raises(ClientError),
    ):
        _settings().weatherapi_key()


def test_secret_presente_retorna_chave() -> None:
    client = MagicMock()
    client.get_secret_value.return_value = {"SecretString": "chave-de-teste"}
    with patch("climatact.settings.boto3.client", return_value=client):
        assert _settings().weatherapi_key() == "chave-de-teste"
    client.get_secret_value.assert_called_once_with(SecretId="climatact/weatherapi-key")


def test_secret_json_com_chave() -> None:
    client = MagicMock()
    client.get_secret_value.return_value = {"SecretString": json.dumps({"api_key": "abc123"})}
    with patch("climatact.settings.boto3.client", return_value=client):
        assert _settings().weatherapi_key() == "abc123"


def test_config_vem_do_ambiente(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AWS_ENDPOINT_URL", "http://floci:4566")
    monkeypatch.setenv("S3_BUCKET", "outro-bucket")
    config = Settings(_env_file=None)
    assert config.aws_endpoint_url == "http://floci:4566"
    assert config.s3_bucket == "outro-bucket"


def test_client_aponta_para_o_emulador() -> None:
    with patch("climatact.settings.boto3.client") as fake_client:
        _settings().s3_client()
    fake_client.assert_called_once_with(
        "s3",
        endpoint_url="http://localhost:4566",
        region_name="us-east-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",
    )
