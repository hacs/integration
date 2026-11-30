"""Test update integration connectivity."""

from unittest.mock import MagicMock, patch

from scripts.update_integration_connectivity import (
    CONNECTIVITY_URL,
    HEADER,
    update_integration_connectivity,
)


def test_update_integration_connectivity(tmp_path):
    """Test that the connectivity slugs are written sorted."""
    response = MagicMock()
    response.json.return_value = [
        {"slug": "zigbee", "name": "Zigbee", "description": "Zigbee devices."},
        {"slug": "cloud", "name": "Cloud", "description": "Services on the internet."},
    ]
    output = tmp_path / "integration_connectivity.py"

    with patch(
        "scripts.update_integration_connectivity.requests.get", return_value=response
    ) as get:
        update_integration_connectivity(output)

    get.assert_called_once_with(CONNECTIVITY_URL, timeout=30)
    assert output.read_text(encoding="utf-8") == f'{HEADER}    "cloud",\n    "zigbee",\n}}\n'
