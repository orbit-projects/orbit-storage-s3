# Copyright 2026-present Orbit Contributors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Opt-in integration coverage against a dedicated S3-compatible bucket."""

from __future__ import annotations

import os
from uuid import uuid4

import pytest

from orbit_storage_s3 import S3Config, S3ObjectStore


@pytest.mark.asyncio
async def test_live_bucket_put_get_list_and_delete() -> None:
    """Exercise real SDK requests under an explicitly selected test prefix."""
    bucket = os.environ.get("ORBIT_S3_TEST_BUCKET")
    prefix = os.environ.get("ORBIT_S3_TEST_PREFIX", "").strip("/")
    if not bucket or not prefix:
        pytest.skip("Set ORBIT_S3_TEST_BUCKET and ORBIT_S3_TEST_PREFIX to enable live S3 coverage.")

    endpoint_url = os.environ.get("ORBIT_S3_TEST_ENDPOINT") or None
    store = S3ObjectStore(
        S3Config(
            bucket=bucket,
            region_name=os.environ.get("ORBIT_S3_TEST_REGION") or None,
            endpoint_url=endpoint_url,
            allow_insecure_http=os.environ.get("ORBIT_S3_TEST_ALLOW_INSECURE_HTTP") == "1",
        )
    )
    run_id = uuid4().hex
    key = f"{prefix}/{run_id}"
    payload = f"orbit S3 integration {run_id}".encode()
    created = False
    try:
        info = await store.put(
            key,
            payload,
            content_type="application/octet-stream",
            metadata={"orbit-test-run": run_id},
        )
        created = True
        assert info.size_bytes == len(payload)

        downloaded = await store.get(key)
        assert downloaded is not None
        async with downloaded:
            assert downloaded.info.content_type == "application/octet-stream"
            assert downloaded.info.metadata["orbit-test-run"] == run_id
            received = b"".join([chunk async for chunk in downloaded.body])
        assert received == payload

        page = await store.list_page(prefix=key, limit=10)
        assert [item.key for item in page.items] == [key]
        assert page.continuation_token is None

        assert await store.delete(key)
        created = False
        assert not await store.delete(key)
    finally:
        try:
            if created:
                await store.delete(key)
        finally:
            await store.aclose()
