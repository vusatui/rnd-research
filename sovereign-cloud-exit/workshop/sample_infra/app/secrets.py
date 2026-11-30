"""Database password from the secrets manager, decrypted with a KMS key whose key material cannot be exported."""
import json

import boto3

sm = boto3.client("secretsmanager")
kms = boto3.client("kms")


def db_password() -> str:
    return json.loads(sm.get_secret_value(SecretId="parcelhub/db")["SecretString"])["password"]
