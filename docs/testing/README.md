# Testing documentation

Start with the [test strategy](TEST_STRATEGY.md), [test case catalog](TEST_CASES.md), [endpoint matrix](ENDPOINT_TEST_MATRIX.md), [execution guide](TEST_EXECUTION_GUIDE.md), and [latest test report](TEST_REPORT.md).

The project uses Django's `TestCase` and test client. Tests create isolated users, categories, questions, attempts, and answers. External question/explanation calls are avoided or mocked. The test runner uses its own test database and does not intentionally write to the tracked local SQLite file.
