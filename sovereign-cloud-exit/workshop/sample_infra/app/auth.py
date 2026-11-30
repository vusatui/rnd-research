"""Customer login. Token checks use Cognito-specific admin calls, not just the standard OIDC discovery document."""
import boto3

idp = boto3.client("cognito-idp")
POOL_ID = "eu-central-1_EXAMPLE"


def disable_customer(username: str) -> None:
    idp.admin_disable_user(UserPoolId=POOL_ID, Username=username)
