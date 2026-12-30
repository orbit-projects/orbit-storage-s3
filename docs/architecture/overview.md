# Orbit Storage S3: architecture and boundaries

## Responsibility

`orbit-storage-s3` implements the `orbit-storage` `ObjectStore` capability using aiobotocore. The
optional `[core]` extra adds the lifecycle plugin; direct use needs only the storage contract and
provider dependencies.

Configure credentials through aiobotocore's standard AWS credential chain (environment, shared
configuration, workload identity/role credentials, or another supported provider). Orbit does not
copy credentials into its own configuration model. HTTPS is required for custom endpoints unless
`allow_insecure_http=True` is explicitly selected for local development. Configure `endpoint_url`
for a compatible object service; endpoint-specific behavior remains outside Core.

```python
from orbit import Application, ApplicationConfig
from orbit_storage_s3 import S3Config, S3ObjectStore
from orbit_storage_s3.plugin import S3ObjectStorePlugin

application = Application(ApplicationConfig(name="reports"))
store = S3ObjectStore(S3Config(bucket="orbit-reports", region_name="us-east-1"))
application.plugins.register(S3ObjectStorePlugin(store))
await application.startup()

await store.put("daily/report.json", b'{"ready": true}', content_type="application/json")
download = await store.get("daily/report.json")
if download is not None:
    async with download:
        async for chunk in download.body:
            consume(chunk)
```

The adapter maps keys and normalized metadata directly to the selected bucket, implements
`ListObjectsV2` pagination, and streams downloads from aiobotocore's response body. Streamed uploads
use sequential S3 multipart requests with bounded adapter buffering (`part_size_bytes`, 8 MiB by
default, plus at most one source chunk) and abort incomplete multipart work after failure or
cancellation. The maximum streamed object size is
bounded by `part_size_bytes * max_parts`; increase the part size deliberately when larger objects
are required, considering the corresponding per-upload memory use. This does not claim S3's full
maximum object size for the default configuration. Downloads hold one of `max_concurrent_downloads`
slots (16 by default, at most 256) for the full response lifetime. The product of `read_chunk_size`
and that concurrency limit is capped at 64 MiB for Orbit-requested response chunks. Store shutdown
rejects new operations and waits for admitted requests and open download streams to finish before
closing the SDK client. Close each `StoredObject` before shutdown and include provider and HTTP
buffers in the memory budget.

`delete` checks object existence before issuing `DeleteObject` to implement the capability's
boolean result; concurrent deletion can race that check. S3 versioning, retention, encryption,
conditional writes, bucket policy, and IAM remain operator/provider concerns. Credentials and raw
SDK exception text are not included in normalized storage errors. The Core plugin registers under
`OBJECT_STORE_DEPENDENCY_KEY` and closes the client at application shutdown. Unit tests use fake
clients for deterministic request and lifecycle cases; an opt-in real-endpoint integration test is
available for a configured non-production bucket.

The adapter follows the official [aiobotocore client and StreamingBody patterns](https://github.com/aio-libs/aiobotocore)
and AWS [ListObjectsV2 continuation-token contract](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjectsV2.html).
