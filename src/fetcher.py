import random
import time
from typing import Any, Dict, List
from src.exceptions import APITimeoutError, DataFormatError
from src.validator import validate_payload


def fetch_mock_data(
    endpoint: str,
    timeout: float = 2.0,
    simulate_mode: str = "random",
) -> Dict[str, Any]:
    """
    Simulates fetching a record from a database or external API.

    Args:
        endpoint: Target resource path (e.g., '/api/v1/users/101').
        timeout: Maximum allowed latency in seconds before raising APITimeoutError.
        simulate_mode: Controls behavior for testing/demos:
                       'success'    -> Fast response with valid data
                       'timeout'    -> Slow response exceeding timeout
                       'bad_format' -> Fast response with corrupted/incomplete data
                       'random'     -> Realistic mix of latency and payload quality
    """
    # 1. Simulate network/database latency
    if simulate_mode == "timeout":
        simulated_latency = timeout + random.uniform(0.5, 1.5)
    elif simulate_mode == "random":
        simulated_latency = random.uniform(0.2, 3.0)
    else:
        simulated_latency = random.uniform(0.1, 0.5)

    # Cap actual sleep at 1.0s so demos run briskly while preserving realistic math
    time.sleep(min(simulated_latency, 1.0))

    if simulated_latency > timeout:
        raise APITimeoutError(
            endpoint=endpoint,
            timeout_seconds=timeout,
            elapsed_seconds=simulated_latency,
        )

    # 2. Simulate server response payloads (1 valid, 3 distinct schema failures)
    mock_responses: List[Any] = [
        {"user_id": 101, "username": "dev_alex", "status": "active"},        # Valid
        {"user_id": "invalid_id", "username": "dev_sam", "status": "active"}, # Wrong type
        {"user_id": 102, "username": "dev_jo"},                              # Missing 'status'
        "502 Bad Gateway - Upstream Server Error",                           # Not a dict
    ]

    if simulate_mode == "success":
        raw_payload = mock_responses[0]
    elif simulate_mode == "bad_format":
        raw_payload = random.choice(mock_responses[1:])
    else:
        raw_payload = random.choice(mock_responses)

    # 3. Validate payload before returning to caller
    return validate_payload(endpoint, raw_payload)


def fetch_with_retry(
    endpoint: str,
    max_retries: int = 3,
    timeout: float = 2.0,
    simulate_mode: str = "random",
) -> Dict[str, Any]:
    """
    Production resilience wrapper:
      - Retries transient APITimeoutError using exponential backoff.
      - Fails fast on DataFormatError (retrying won't fix broken data schemas).
    """
    for attempt in range(1, max_retries + 1):
        try:
            print(f"  [Attempt {attempt}/{max_retries}] Requesting {endpoint}...")
            return fetch_mock_data(
                endpoint=endpoint,
                timeout=timeout,
                simulate_mode=simulate_mode,
            )

        except APITimeoutError as e:
            print(f"  -> Transient Timeout: {e}")
            if attempt == max_retries:
                print("  -> Max retries exhausted. Escalating APITimeoutError.")
                raise
            backoff_seconds = 0.5 * (2 ** (attempt - 1))
            print(f"  -> Backing off for {backoff_seconds:.1f}s before retry...")
            time.sleep(backoff_seconds)

        except DataFormatError as e:
            print(f"  -> Fatal Schema Violation (No Retry): {e}")
            raise

    # Defensive fallback (unreachable because loop either returns or raises)
    raise RuntimeError("Unexpected exit from retry loop")