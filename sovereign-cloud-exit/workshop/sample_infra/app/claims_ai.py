"""Damage-claim triage with a managed LLM. Calls Bedrock directly with a provider-specific request body and a guardrail id."""
import json

import boto3

bedrock = boto3.client("bedrock-runtime")


def classify_claim(text: str) -> dict:
    body = {"anthropic_version": "bedrock-2023-05-31", "max_tokens": 200,
            "messages": [{"role": "user", "content": f"Classify this damage claim as JSON: {text}"}]}
    r = bedrock.invoke_model(modelId="eu.anthropic.claude-sonnet-4-5-20250929-v1:0", body=json.dumps(body),
                             guardrailIdentifier="claims-guardrail", guardrailVersion="1")
    return json.loads(json.loads(r["body"].read())["content"][0]["text"])
