"""Tests for HacsBase.async_download_file URL handling."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.hacs.base import HacsBase

RAW = "https://raw.githubusercontent.com/octocat/repo"
RELEASE = "https://github.com/octocat/repo/releases/download"


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        pytest.param(
            f"{RAW}/tags/1.0.0/hacs.json",
            f"{RAW}/1.0.0/hacs.json",
            id="raw-tag-ref",
        ),
        pytest.param(
            f"{RELEASE}/tags/1.0.0/hacs.zip",
            f"{RELEASE}/1.0.0/hacs.zip",
            id="release-asset-tag-ref",
        ),
        pytest.param(
            f"{RAW}/refs/heads/fix/some-tags/hacs.json",
            f"{RAW}/refs/heads/fix/some-tags/hacs.json",
            id="branch-ending-in-tags",
        ),
        pytest.param(
            f"{RAW}/main/docs/tags/readme.md",
            f"{RAW}/main/docs/tags/readme.md",
            id="file-path-with-tags",
        ),
        pytest.param(
            "https://github.com/octocat/repo/archive/refs/tags/1.0.0.zip",
            "https://github.com/octocat/repo/archive/refs/tags/1.0.0.zip",
            id="tag-archive",
        ),
        pytest.param(
            "https://example.com/tags/1.0.0/file.json",
            "https://example.com/tags/1.0.0/file.json",
            id="non-github-url",
        ),
    ],
)
async def test_async_download_file_only_strips_tag_ref_prefix(
    hacs: HacsBase, url: str, expected: str
) -> None:
    """Only the "tags/" ref prefix of a URL is stripped."""
    response = MagicMock(status=200, read=AsyncMock(return_value=b"{}"))
    hacs.session = MagicMock()
    hacs.session.get = AsyncMock(return_value=response)

    assert await hacs.async_download_file(url) == b"{}"
    assert hacs.session.get.call_args.kwargs["url"] == expected


async def test_async_download_file_keep_url(hacs: HacsBase) -> None:
    """keep_url requests the URL verbatim."""
    response = MagicMock(status=200, read=AsyncMock(return_value=b"{}"))
    hacs.session = MagicMock()
    hacs.session.get = AsyncMock(return_value=response)

    url = f"{RAW}/tags/1.0.0/hacs.json"
    await hacs.async_download_file(url, keep_url=True)
    assert hacs.session.get.call_args.kwargs["url"] == url
