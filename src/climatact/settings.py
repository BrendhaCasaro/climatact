"""Configuracao nao sensivel e leitura da chave via Secrets Manager.

A chave da WeatherAPI nunca fica em arquivo, variavel versionada ou log:
ela e buscada em runtime pelo metodo ``weatherapi_key``.
"""

from __future__ import annotations

import json
from typing import Any

import boto3
from botocore.client import BaseClient
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Valores lidos do ambiente (ou do `.env` para configuracao nao sensivel)."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    aws_endpoint_url: str = Field(default="http://localhost:4566")
    aws_default_region: str = Field(default="us-east-1")
    aws_access_key_id: str = Field(default="test")
    aws_secret_access_key: str = Field(default="test")
    s3_bucket: str = Field(default="climatact-raw")
    weatherapi_secret_id: str = Field(default="climatact/weatherapi-key")

    def client(self, service_name: str) -> BaseClient:
        """Cliente boto3 no Floci. Na migracao, basta remover ``endpoint_url``."""
        return boto3.client(
            service_name,
            endpoint_url=self.aws_endpoint_url,
            region_name=self.aws_default_region,
            aws_access_key_id=self.aws_access_key_id,
            aws_secret_access_key=self.aws_secret_access_key,
        )

    def s3_client(self) -> BaseClient:
        return self.client("s3")

    def secrets_manager_client(self) -> BaseClient:
        return self.client("secretsmanager")

    def weatherapi_key(self) -> str:
        """Busca a chave em runtime. O valor nunca e registrado em log."""
        secret = self.secrets_manager_client().get_secret_value(SecretId=self.weatherapi_secret_id)
        value: str = secret["SecretString"]
        try:
            parsed: Any = json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return value.strip()

        if isinstance(parsed, dict):
            for campo in ("api_key", "key", "WEATHERAPI_API_KEY"):
                candidate = parsed.get(campo)
                if isinstance(candidate, str) and candidate.strip():
                    return candidate.strip()
        raise ValueError("O secret da WeatherAPI nao contem uma chave valida")
