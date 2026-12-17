from datetime import datetime, timezone
from types import SimpleNamespace

import gcs


class FakeBucket:
    def __init__(self, listing):
        self.listing = listing
        self.kwargs = None

    def list_blobs(self, **kwargs):
        self.kwargs = kwargs
        return self.listing


class FakeListing(list):
    prefixes = ()


def test_lists_directories_and_formats_blob_metadata(monkeypatch):
    updated = datetime(2026, 1, 2, 3, 4, tzinfo=timezone.utc)
    listing = FakeListing([
        SimpleNamespace(name="release/small.bin", size=512, updated=updated),
        SimpleNamespace(name="release/kilobyte.bin", size=1024, updated=updated),
        SimpleNamespace(name="release/megabyte.bin", size=1024 * 1024, updated=updated),
    ])
    listing.prefixes = {"release/zeta/", "release/alpha/"}
    bucket = FakeBucket(listing)
    client = SimpleNamespace(bucket=lambda name: bucket)
    monkeypatch.setattr(gcs, "storage_client", client)

    dirs, files = gcs.list_blobs_with_prefix("artifacts", "release/")

    assert dirs == ["alpha/", "zeta/"]
    assert files == {
        "small.bin": {
            "size": 512,
            "updated": "02-Jan-2026 03:04",
            "last_modified": "2026-01-02T03:04:00Z",
        },
        "kilobyte.bin": {
            "size": "1K",
            "updated": "02-Jan-2026 03:04",
            "last_modified": "2026-01-02T03:04:00Z",
        },
        "megabyte.bin": {
            "size": "1M",
            "updated": "02-Jan-2026 03:04",
            "last_modified": "2026-01-02T03:04:00Z",
        },
    }
    assert bucket.kwargs["prefix"] == "release/"
    assert bucket.kwargs["delimiter"] == "/"
