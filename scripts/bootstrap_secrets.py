"""Cria ou atualiza o secret da WeatherAPI no Floci.

Uso (o valor nunca deve aparecer no historico do shell):

    read -sr WEATHERAPI_API_KEY
    export WEATHERAPI_API_KEY
    uv run python scripts/bootstrap_secrets.py
    unset WEATHERAPI_API_KEY
"""

from __future__ import annotations

import os
import sys

from botocore.exceptions import ClientError

from climatact.settings import Settings


def _secret_nao_existe(exc: ClientError) -> bool:
    return exc.response.get("Error", {}).get("Code") == "ResourceNotFoundException"


def main() -> int:
    api_key = os.environ.get("WEATHERAPI_API_KEY", "").strip()
    if not api_key:
        print(
            "ERRO: defina WEATHERAPI_API_KEY no ambiente. "
            "Use 'read -sr' para nao deixar o valor no historico do shell.",
            file=sys.stderr,
        )
        return 2

    settings = Settings()
    client = settings.secrets_manager_client()
    try:
        client.get_secret_value(SecretId=settings.weatherapi_secret_id)
    except ClientError as exc:
        if not _secret_nao_existe(exc):
            raise
        client.create_secret(
            Name=settings.weatherapi_secret_id,
            SecretString=api_key,
            Description="Chave da WeatherAPI no ambiente local (Floci)",
        )
        acao = "criado"
    else:
        client.put_secret_value(
            SecretId=settings.weatherapi_secret_id,
            SecretString=api_key,
        )
        acao = "atualizado"

    print(f"Secret {settings.weatherapi_secret_id!r} {acao}. Valor nao exibido.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
