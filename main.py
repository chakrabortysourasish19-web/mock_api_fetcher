import logging
from src.exceptions import APITimeoutError, DataFetcherError, DataFormatError
from src.fetcher import fetch_with_retry

# Configure structured production-style logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%H:%M:%S",
)


def run_demo() -> None:
    """Executes four distinct scenarios to demonstrate custom exception handling."""
    scenarios = [
        ("1. Healthy Server Response", "/api/v1/users/101", "success"),
        ("2. Slow Server (Retries Exhausted)", "/api/v1/users/102", "timeout"),
        ("3. Corrupted Payload (Fail Fast)", "/api/v1/users/103", "bad_format"),
        ("4. Unpredictable Production Traffic", "/api/v1/users/999", "random"),
    ]

    for title, endpoint, mode in scenarios:
        print(f"\n{'=' * 60}")
        print(f"SCENARIO: {title}")
        print(f"{'=' * 60}")

        try:
            record = fetch_with_retry(
                endpoint=endpoint,
                max_retries=3,
                timeout=1.5,
                simulate_mode=mode,
            )
            logging.info(f"SUCCESS -> Retrieved valid user record: {record}")

        except APITimeoutError as e:
            logging.error(
                f"OPS ALERT -> Endpoint '{e.endpoint}' failed after retries "
                f"(Elapsed: {e.elapsed_seconds:.2f}s | Limit: {e.timeout_seconds:.2f}s)"
            )

        except DataFormatError as e:
            logging.error(
                f"DATA CONTRACT ALERT -> Schema violation on '{e.endpoint}' | "
                f"Reason: {e.reason} | Raw Payload: {e.raw_payload!r}"
            )

        except DataFetcherError as e:
            # Fallback catch-all for any future custom exceptions in this hierarchy
            logging.critical(f"UNHANDLED FETCHER ERROR -> {e}")


if __name__ == "__main__":
    run_demo()