# bucketlister-gcs
Python version of bucketlister for GCS

Replaces fuctionality from https://github.com/mozilla-services/product-delivery-tools/tree/47f31f014cf21dc6e7e774ddc28e51a6f9eeba54/bucketlister

# Local development

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then sync the locked dependencies:

```
uv sync --locked
```

The app uses Google Application Default Credentials to access GCS. Set `GCS_PRODUCTDELIVERY_BUCKET` to override the default bucket and `MEMCACHED_SERVER` to choose the cache host.

Run the app or populate the configured cache paths with:

```
uv run python main.py
uv run python pregenerate.py
```

Run the local checks with:

```
uv run ruff check .
uv run pytest
```

Add or update dependencies with `uv add` and `uv add --dev`; commit the resulting `uv.lock` changes with `pyproject.toml`.
