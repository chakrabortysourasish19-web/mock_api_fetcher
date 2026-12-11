# Mock API Data Fetcher with Custom Exceptions

A modular Python project demonstrating production-grade error handling, custom exception hierarchies, schema validation, and resilient retry strategies.

## Project Structure

```text
mock_api_fetcher/
├── src/
│   ├── __init__.py
│   ├── exceptions.py   # Custom exception hierarchy (DataFetcherError, APITimeoutError, DataFormatError)
│   ├── validator.py    # Payload schema & type validation
│   └── fetcher.py      # Mock API simulator & exponential backoff retry engine
├── tests/
│   ├── __init__.py
│   └── test_fetcher.py # Unit tests verifying exception triggers & retry behavior
├── main.py             # Entry point demonstrating 4 production scenarios
└── README.md