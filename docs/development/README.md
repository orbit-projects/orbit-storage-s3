# Orbit Storage S3: development

This package declares support for `>=3.11,<3.15` in `pyproject.toml`. That declaration is distinct from evidence that hosted CI ran.

Use the checks for each language manifest present in this repository:

### Python package

```bash
python -m pip install -e '.[dev]' build
pytest
ruff check src tests
ruff format --check src tests
mypy
python -m pip install --upgrade 'setuptools>=84.1.0'
python -m pip_audit --skip-editable --progress-spinner off
```

Optional SDKs and live-service tests are described by the package README. Do not run an opt-in live test against a shared or production service unless its own documentation explicitly supports that use.

## Contribution expectations

Add focused regression coverage for behavior changes. Update the README and relevant guide when a contract, configuration option, security property, lifecycle rule, or operational assumption changes. Report the exact versions and services exercised; local checks do not imply hosted CI or release validation.

The previously recorded local quality matrix passed on CPython 3.11, 3.12, 3.13, and 3.14 with
7 tests, Ruff lint and format checks, strict mypy, and wheel/sdist builds on each interpreter. The
shutdown-retry regression added since then passed in the current CPython 3.13.15 check; it has not
yet been rerun across the full interpreter matrix. Tests use injected clients and do not verify AWS
IAM, a specific S3-compatible service, network performance, or hosted CI.

Lifecycle regression coverage includes client contexts whose first close fails or is cancelled and
whose later close succeeds. These checks verify adapter ownership and retry behavior with fake SDK
contexts; they do not establish how a specific provider behaves during network or process failure.

## Release readiness

Before publication, align the alpha version and supported CPython 3.11–3.14 range in `pyproject.toml`,
`CHANGELOG.md`, and release notes. CI installs each built archive into a separate temporary target
without resolving dependencies and verifies imports from both. Inspect both distributions for the
adapter, optional Core plugin, license, typing marker, and aiobotocore metadata. Verify the documented aiobotocore/botocore
compatibility range and avoid making an AWS SDK dependency mandatory in Orbit Storage or Core.

Review upload/download and lifecycle behavior. Confirm ListObjectsV2 continuation-token handling,
streamed response ownership, and sequential multipart upload with bounded part buffers and
concurrency. Check that `part_size_bytes * max_concurrent_stream_uploads` stays at or below 64 MiB,
and that failures/cancellation abort incomplete multipart work. The advertised maximum stream size
is `part_size_bytes * max_parts`; do not imply the provider's full object-size limit. Preserve
shutdown retry behavior after client close failure, idempotent successful close, and rejection of
new operations after shutdown starts.

Review retry and consistency semantics. `total_max_attempts` includes the initial call and ranges
from 1 to 10; the explicit setting takes precedence over SDK environment/shared configuration.
`delete` performs an existence check before deletion, so concurrent deletion can affect its boolean
result. Keep versioning, retention, encryption, conditional writes, bucket policy, and IAM
operator-owned. The CLI access check lists at most one object without showing names, but requires
`s3:ListBucket`.

Verify credential safety and transport defaults: standard AWS credential chain, HTTPS for custom
endpoints unless insecure HTTP is explicitly opted in for local development, no credentials or raw
SDK exception text in normalized errors. Separate fake-client tests and hosted CI from S3-backed
evidence. Any provider validation should name S3 or compatible service, endpoint, region/version,
credential mode and permissions, multipart/cancellation cases, response streaming, retries, and
close-failure behavior. Current tests do not establish IAM, network, performance, or failover
behavior; state those gaps.
