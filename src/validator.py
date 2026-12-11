from typing import Any, Dict, Set
from src.exceptions import DataFormatError

# Define the expected schema contract for a valid user record
REQUIRED_KEYS: Set[str] = {"user_id", "username", "status"}
VALID_STATUSES: Set[str] = {"active", "inactive", "suspended"}


def validate_payload(endpoint: str, payload: Any) -> Dict[str, Any]:
    """
    Validates that the simulated API response matches our expected schema.

    Raises:
        DataFormatError: If the payload is empty, not a dictionary, missing
                         required fields, or contains invalid field types/values.
    """
    # 1. Check for empty or None response
    if payload is None:
        raise DataFormatError(
            endpoint=endpoint,
            reason="Received empty (None) response from server",
            raw_payload=payload,
        )

    # 2. Ensure the payload is a JSON-like dictionary
    if not isinstance(payload, dict):
        raise DataFormatError(
            endpoint=endpoint,
            reason=f"Expected dictionary payload, got {type(payload).__name__}",
            raw_payload=payload,
        )

    # 3. Check for missing required fields using set difference
    missing_keys = REQUIRED_KEYS - payload.keys()
    if missing_keys:
        raise DataFormatError(
            endpoint=endpoint,
            reason=f"Missing required keys: {sorted(missing_keys)}",
            raw_payload=payload,
        )

    # 4. Validate individual field types and allowed values
    if not isinstance(payload["user_id"], int) or isinstance(payload["user_id"], bool):
        raise DataFormatError(
            endpoint=endpoint,
            reason=f"'user_id' must be an integer, got {type(payload['user_id']).__name__}",
            raw_payload=payload,
        )

    if not isinstance(payload["username"], str) or not payload["username"].strip():
        raise DataFormatError(
            endpoint=endpoint,
            reason="'username' must be a non-empty string",
            raw_payload=payload,
        )

    if payload["status"] not in VALID_STATUSES:
        raise DataFormatError(
            endpoint=endpoint,
            reason=f"Invalid 'status' value '{payload['status']}'. Expected one of {sorted(VALID_STATUSES)}",
            raw_payload=payload,
        )

    return payload