"""Starts the damage-claim workflow. The workflow itself is a Step Functions state machine (Amazon States Language)."""
import json

import boto3

sfn = boto3.client("stepfunctions")


def start_claim(claim_id: str) -> None:
    sfn.start_execution(stateMachineArn="arn:aws:states:eu-central-1:111122223333:stateMachine:damage-claims",
                        input=json.dumps({"claim_id": claim_id}))
