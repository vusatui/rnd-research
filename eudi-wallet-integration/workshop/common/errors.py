class VerificationError(Exception):
    """Raised when a credential, presentation, request or trust check fails.

    The first word of the message is a stable reason code (e.g. "untrusted_issuer") so tests and
    policy code can branch on it without parsing prose.
    """

    @property
    def code(self) -> str:
        return str(self.args[0]).split(":", 1)[0] if self.args else "unknown"
