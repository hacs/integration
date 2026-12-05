"""Tests for HacsBase.async_download_file URL handling."""

from unittest.mock import AsyncMock, MagicMock

from custom_components.hacs.base import HacsBase

RAW = "https://raw.githubusercontent.com/octocat/repo"


CASES = [
    (f"{RAW}/tags/1.0.0/hacs.json", f"{RAW}/1.0.0/hacs.json"),
    (f"{RAW}/main/hacs.json", f"{RAW}/main/hacs.json"),
    # A branch whose name ends in "tags" must not lose that part.
    (f"{RAW}/fix-tags/hacs.json", f"{RAW}/fix-tags/hacs.json"),
    (f"{RAW}/tags/fix-tags/hacs.json", f"{RAW}/fix-tags/hacs.json"),
]


async def test_async_download_file_strips_only_tag_ref_prefix(hacs: HacsBase):
    response = MagicMock(status=200)
    response.read = AsyncMock(return_value=b"{}")
    hacs.session = MagicMock()
    hacs.session.get = AsyncMock(return_value=response)

    for url, expected in CASES:
        assert await hacs.async_download_file(url) == b"{}"
        assert hacs.session.get.call_args.kwargs["url"] == expected


async def test_async_download_file_keep_url(hacs: HacsBase):
    response = MagicMock(status=200)
    response.read = AsyncMock(return_value=b"{}")
    hacs.session = MagicMock()
    hacs.session.get = AsyncMock(return_value=response)

    url = f"{RAW}/tags/1.0.0/hacs.json"
    await hacs.async_download_file(url, keep_url=True)
    assert hacs.session.get.call_args.kwargs["url"] == url
