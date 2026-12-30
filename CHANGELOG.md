# Changelog

Notable changes to `orbit-storage-s3` are recorded here.

## Unreleased

- Remove manifest and source-path inventories from the architecture guide.

- Remove checkout-specific installation commands from public documentation.
- Reject S3 endpoint URLs with invalid ports or surrounding whitespace during configuration.
- Add opt-in live S3 coverage for object upload, download, listing, and cleanup under a configured
  test prefix.
- Remove stale local test, lint, type-check, and build results from the development guide.
- Finish S3 response-body cleanup before propagating cancellation so shutdown cannot close the
  client while a cancelled stream close is still releasing its connection.
- Drain admitted requests and open download streams before closing the S3 client.
- Depend on the `orbit-framework-storage` distribution; Python imports remain
  `orbit_storage`.
- Install the built wheel and source distribution into isolated targets and import the installed
  package in CI.
- Initial release notes for the S3 object adapter, including bounded multipart streaming uploads,
  paginated listing, streamed downloads, and async client lifecycle handling.
- Documented SDK retry configuration and operator-owned bucket, IAM, versioning, retention, and
  encryption policy. No live S3 or compatible endpoint validation is claimed.
