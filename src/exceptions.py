from typing import Any, Optional


class DataFetcherError(Exception):
    """Base exception for all errors raised by the mock data fetcher."""

    def __init__(self, message: str, endpoint: Optional[str] = None) -> None:
        self.endpoint = endpoint
        self.message = message
        formatted_message = f"[{endpoint}] {message}" if endpoint else message
        super().__init__(formatted_message)


class APITimeoutError(DataFetcherError):
    """Raised when a simulated database or API request exceeds the allowed timeout."""

    def __init__(
        self,
        endpoint: str,
        timeout_seconds: float,
        elapsed_seconds: float,
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self.elapsed_seconds = elapsed_seconds
        message = (
            f"Request timed out after {elapsed_seconds:.2f}s "
            f"(limit: {timeout_seconds:.2f}s)"
        )
        super().__init__(message, endpoint=endpoint)


class DataFormatError(DataFetcherError):
    """Raised when the returned data is malformed, incomplete, or fails validation."""

    def __init__(
        self,
        endpoint: str,
        reason: str,
        raw_payload: Any = None,
    ) -> None:
        self.reason = reason
        self.raw_payload = raw_payload
        message = f"Invalid data format: {reason}"
        super().__init__(message, endpoint=endpoint)