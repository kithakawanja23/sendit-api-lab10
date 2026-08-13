\## Lab 10: Exercise Answers \& Conceptual Evaluation



\---



\### Exercise 1: Integration Testing



\#### Q1: How is an integration test different from a unit test?

\* \*\*Unit Tests\*\* verify individual functions, endpoints, or classes in complete isolation from external systems, often using heavy mocking.

\* \*\*Integration Tests\*\* verify how multiple components (such as Database, Authentication middleware, Product routes, and Business logic) interact together end-to-end.



\#### Q2: Why is it important to test the full flow?

Testing the full flow ensures that state handoffs (e.g., passing a Bearer token received from `/login` to protected `/products` routes) work seamlessly, revealing edge cases, database constraints, and side effects that isolated unit tests miss.



\---



\### Exercise 2: Load / Benchmark Testing



\#### Q1: How many requests per second can your API handle?

\* \*\*Local Benchmark Result:\*\* \~77.8 Operations Per Second (OPS) / Requests Per Second on SQLite in-memory setup during single-threaded test execution (`pytest-benchmark`).

\* \*\*Expected Production Capacity:\*\* \~400–1,200 req/sec when hosted using multi-worker Uvicorn and PostgreSQL.



\#### Q2: What is the bottleneck?

\* \*\*Synchronous Database I/O:\*\* Sequential database writes and reads.

\* \*\*Single-threaded Event Loop:\*\* Default Uvicorn process handling synchronous operations.

\* \*\*Password Hashing Overhead:\*\* CPU-bound password hashing algorithms (`bcrypt` / `argon2`) during authentication checks.



\#### Q3: How would you improve performance?

1\. \*\*Asynchronous Drivers:\*\* Migrate from synchronous database calls to async drivers (`asyncpg`).

2\. \*\*Horizontal Scaling:\*\* Deploy Uvicorn with multiple worker processes (`uvicorn main:app --workers 4`).

3\. \*\*Caching Layer:\*\* Introduce Redis caching for high-frequency `GET /products` read requests.

4\. \*\*Database Connection Pooling:\*\* Maintain persistent database connection pools to reduce connection overhead.



\---



\### Exercise 3: CI/CD Pipeline



\#### Q1: Why should you run tests on multiple Python versions?

Running matrix builds across Python versions (e.g., Python 3.11 and 3.12) guarantees cross-version compatibility, ensuring that standard library updates, type hint changes, or dependency deprecations do not break the API in different runtime environments.



\#### Q2: Why is it important to run linters in CI?

Linters (like `ruff`) automatically enforce static code quality standards, detect potential runtime bugs, identify unused variables, and maintain uniform formatting across team contributions before code can be merged into production.

