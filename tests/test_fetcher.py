import unittest
from unittest.mock import patch
from src.exceptions import APITimeoutError, DataFetcherError, DataFormatError
from src.fetcher import fetch_mock_data, fetch_with_retry
from src.validator import validate_payload


class TestMockAPIFetcher(unittest.TestCase):
    """Automated test suite verifying custom exception behavior and retry logic."""

    def test_valid_payload_passes(self) -> None:
        """Ensure valid dictionary data passes schema validation cleanly."""
        sample = {"user_id": 101, "username": "alex", "status": "active"}
        result = validate_payload("/api/v1/users/101", sample)
        self.assertEqual(result, sample)

    def test_missing_keys_raises_data_format_error(self) -> None:
        """Ensure incomplete dictionaries raise DataFormatError with context."""
        incomplete_payload = {"user_id": 101, "username": "alex"}  # Missing 'status'
        with self.assertRaises(DataFormatError) as context:
            validate_payload("/api/v1/users/101", incomplete_payload)

        err = context.exception
        self.assertEqual(err.endpoint, "/api/v1/users/101")
        self.assertIn("status", err.reason)
        self.assertEqual(err.raw_payload, incomplete_payload)

    def test_wrong_type_raises_data_format_error(self) -> None:
        """Ensure non-dict responses or bad field types raise DataFormatError."""
        with self.assertRaises(DataFormatError):
            validate_payload("/api/v1/users/101", "502 Bad Gateway")

        with self.assertRaises(DataFormatError):
            validate_payload(
                "/api/v1/users/101",
                {"user_id": True, "username": "alex", "status": "active"},
            )

    def test_timeout_mode_raises_api_timeout_error(self) -> None:
        """Ensure slow simulated latency raises APITimeoutError."""
        with self.assertRaises(APITimeoutError) as context:
            fetch_mock_data("/api/v1/users/102", timeout=1.0, simulate_mode="timeout")

        err = context.exception
        self.assertEqual(err.endpoint, "/api/v1/users/102")
        self.assertGreater(err.elapsed_seconds, err.timeout_seconds)

    def test_exception_inheritance_hierarchy(self) -> None:
        """Verify both custom errors inherit from DataFetcherError."""
        self.assertTrue(issubclass(APITimeoutError, DataFetcherError))
        self.assertTrue(issubclass(DataFormatError, DataFetcherError))

    @patch("src.fetcher.fetch_mock_data")
    def test_retry_succeeds_after_transient_timeout(self, mock_fetch) -> None:
        """Verify fetch_with_retry recovers if a timeout succeeds on retry."""
        expected_data = {"user_id": 101, "username": "alex", "status": "active"}
        mock_fetch.side_effect = [
            APITimeoutError("/api/v1/users/101", 1.0, 2.0),  # Attempt 1 fails
            expected_data,                                   # Attempt 2 succeeds
        ]

        result = fetch_with_retry("/api/v1/users/101", max_retries=3)
        self.assertEqual(result, expected_data)
        self.assertEqual(mock_fetch.call_count, 2)

    @patch("src.fetcher.fetch_mock_data")
    def test_fail_fast_on_data_format_error(self, mock_fetch) -> None:
        """Verify fetch_with_retry does NOT retry on DataFormatError."""
        mock_fetch.side_effect = DataFormatError("/api/v1/users/103", "Malformed JSON")

        with self.assertRaises(DataFormatError):
            fetch_with_retry("/api/v1/users/103", max_retries=3)

        # Must only be called once (zero retries)
        self.assertEqual(mock_fetch.call_count, 1)


if __name__ == "__main__":
    unittest.main()