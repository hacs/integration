from unittest.mock import patch

import pytest

from custom_components.hacs.base import HacsBase
from custom_components.hacs.repositories.base import HacsRepository

from tests.common import MockedResponse, ResponseMocker, client_session_proxy


@pytest.mark.parametrize("version,expected", [
    ("1.0.0", {"name": "Integration basic 1.0.0"}),
    ("tags/1.0.0", {"name": "Integration basic 1.0.0"}),
    ("99.99.99", None),
])
async def test_get_hacs_json_raw(
    hacs: HacsBase,
    version: str,
    expected: dict | None,
    response_mocker: ResponseMocker,
):
    repository = HacsRepository(hacs=hacs)
    repository.data.full_name = "hacs-test-org/integration-basic"

    hacs.session = await client_session_proxy(hacs.hass)
    manifest = await repository.get_hacs_json_raw(version=version)

    if expected is not None:
        assert manifest["name"] == expected["name"]
    else:
        assert manifest is None


async def test_get_hacs_json_raw_branch_name_ending_in_tags(
    hacs: HacsBase,
    response_mocker: ResponseMocker,
):
    """A branch name ending in "tags" must not lose that part of the URL."""
    repository = HacsRepository(hacs=hacs)
    repository.data.full_name = "hacs-test-org/integration-basic"
    response_mocker.add(
        "https://raw.githubusercontent.com/hacs-test-org/integration-basic/"
        "refs/heads/fix/some-tags/hacs.json",
        MockedResponse(content='{"name": "Integration basic branch"}'),
    )

    manifest = await repository.get_hacs_json_raw(version="refs/heads/fix/some-tags")

    assert manifest is not None
    assert manifest["name"] == "Integration basic branch"


async def test_get_hacs_json_raw_with_exception(hacs: HacsBase):
    """Test that get_hacs_json_raw returns None on exception due to decorator."""
    repository = HacsRepository(hacs=hacs)
    repository.data.full_name = "hacs-test-org/integration-basic"

    # Mock the async_download_file to raise an exception
    with patch.object(hacs, "async_download_file", side_effect=Exception("Test exception")):
        result = await repository.get_hacs_json_raw(version="1.0.0")
        assert result is None

    # Mock the json_loads to raise an exception
    with patch("custom_components.hacs.repositories.base.json_loads", side_effect=ValueError("Invalid JSON")):
        result = await repository.get_hacs_json_raw(version="1.0.0")
        assert result is None
