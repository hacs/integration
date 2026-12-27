from base64 import b64encode
from unittest.mock import AsyncMock, MagicMock

from aiogithubapi.objects.repository.content import AIOGitHubAPIRepositoryTreeContent

from custom_components.hacs.validate.hacsjson import Validator

test_tree = [
    AIOGitHubAPIRepositoryTreeContent(
        attributes={"path": "hacs.json", "type": "file"},
        repository="test/test",
        ref="main"),
    AIOGitHubAPIRepositoryTreeContent(
        attributes={"path": "README.md", "type": "file"},
        repository="test/test",
        ref="main"),
]


async def test_hacs_manifest_no_manifest(repository, caplog):
    check = Validator(repository)
    await check.execute_validation()
    assert check.failed
    assert "no 'hacs.json'" in caplog.text


async def test_hacs_manifest_with_valid_manifest(repository):
    repository.tree = test_tree
    repository.data.category = "integration"

    repository.hacs.async_download_file = AsyncMock(return_value=b'{"name": "test"}')

    check = Validator(repository)
    await check.execute_validation()
    assert not check.failed


async def test_hacs_manifest_with_invalid_manifest(repository):
    repository.tree = test_tree

    repository.hacs.async_download_file = AsyncMock(return_value=b'{"not": "valid"}')

    check = Validator(repository)
    await check.execute_validation()
    assert check.failed


async def test_hacs_manifest_with_missing_filename(repository, caplog):
    repository.tree = test_tree
    repository.data.category = "integration"

    repository.hacs.async_download_file = AsyncMock(
        return_value=b'{"name": "test", "zip_release": true, "hacs": "0.0.0"}'
    )

    check = Validator(repository)
    await check.execute_validation()
    assert check.failed
    assert (
        "<Validation hacsjson> failed:  zip_release is True, but filename is not set (More info: https://hacs.xyz/docs/publish/include#check-hacs-manifest )"
        in caplog.text
    )


async def test_hacs_manifest_integration_zip_release_with_filename(repository):
    repository.tree = test_tree
    repository.data.category = "integration"

    repository.hacs.async_download_file = AsyncMock(
        return_value=b'{"name": "test", "zip_release": true, "filename": "file.zip"}'
    )

    check = Validator(repository)
    await check.execute_validation()
    assert not check.failed


async def test_hacs_manifest_uses_api_content(repository, caplog):
    repository.tree = test_tree
    repository.hacs.system.action = True
    repository.force_branch = True
    repository.ref = "main"
    repository.common_update_data = AsyncMock()
    response = MagicMock()
    response.data.content = b64encode(b'{"name":"test"}').decode()
    repository.hacs.async_github_api_method = AsyncMock(return_value=response)
    repository.hacs.async_download_file = AsyncMock(return_value=None)

    await repository.common_validate()
    check = Validator(repository)
    await check.execute_validation()
    assert not check.failed
    repository.hacs.async_download_file.assert_not_awaited()

    # HacsManifest drops unknown keys, but the schema must still reject them.
    response.data.content = b64encode(b'{"name":"test","unexpected":true}').decode()
    await repository.common_validate()
    await check.execute_validation()
    assert check.failed
    assert "unexpected" in caplog.text
    repository.hacs.async_download_file.assert_not_awaited()


async def test_hacs_manifest_refresh_and_ref_change(repository):
    repository.tree = test_tree
    repository.hacs.system.action = True
    response = MagicMock()
    response.data.content = b64encode(b'{"name":"old"}').decode()
    repository.hacs.async_github_api_method = AsyncMock(side_effect=[response, None])
    repository.hacs.async_download_file = AsyncMock(return_value=b'{"name":"new"}')

    await repository.async_get_hacs_json(ref="main")
    assert await repository.get_hacs_json_raw(version="other") == {"name": "new"}
    repository.hacs.async_download_file.assert_awaited_once_with(
        "https://raw.githubusercontent.com/test/test/other/hacs.json",
        nolog=True,
        handle_rate_limit=True,
    )

    # A failed refresh must not reuse the previous contents of the same branch.
    await repository.async_get_hacs_json(ref="main")
    assert await repository.get_hacs_json_raw(version="main") == {"name": "new"}


async def test_hacs_manifest_download_failure(repository, caplog):
    repository.tree = test_tree
    repository.hacs.async_download_file = AsyncMock(return_value=None)
    check = Validator(repository)
    await check.execute_validation()
    assert check.failed
    assert "Could not download 'hacs.json'" in caplog.text


async def test_hacs_manifest_invalid_json(repository, caplog):
    repository.tree = test_tree
    repository.hacs.async_download_file = AsyncMock(return_value=b"{")
    check = Validator(repository)
    await check.execute_validation()
    assert check.failed
    assert "'hacs.json' contains invalid JSON" in caplog.text
