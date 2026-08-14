"""
Authentication module.

Validates the shared password used by
the remote controller before executing
any system command.
"""

import hmac

from config import AGENT_PASSWORD


def authenticate(password):
    """
    Validate a controller password.

    Uses a constant-time comparison to avoid
    simple timing attacks.

    Args:
        password (str): Password sent by the controller.

    Returns:
        bool:
            True if the password matches.
    """

    if password is None:
        return False

    return hmac.compare_digest(
        str(password),
        str(AGENT_PASSWORD)
    )