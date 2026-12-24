# Changelog

Notable changes to `orbit-storage-s3` are recorded here.

## Unreleased

- Drain admitted requests and open download streams before closing the S3 client.
- Depend on the collision-free `orbit-projects-storage` distribution; Python imports remain
  `orbit_storage`.
- Install the built wheel and source distribution into isolated targets and import the installed
  package in CI.
- Initial release notes for the S3 object adapter, including bounded multipart streaming uploads,
  paginated listing, streamed downloads, and async client lifecycle handling.
- Documented SDK retry configuration and operator-owned bucket, IAM, versioning, retention, and
  encryption policy. No live S3 or compatible endpoint validation is claimed.
