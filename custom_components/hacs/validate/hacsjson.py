from __future__ import annotations

from voluptuous.error import Invalid
from voluptuous.humanize import humanize_error

from ..enums import HacsCategory, RepositoryFile
from ..repositories.base import HacsManifest, HacsRepository
from ..utils.json import json_loads
from ..utils.validate import HACS_MANIFEST_JSON_SCHEMA
from .base import ActionValidationBase, ValidationException


async def async_setup_validator(repository: HacsRepository) -> Validator:
    """Set up this validator."""
    return Validator(repository=repository)


class Validator(ActionValidationBase):
    """Validate the repository."""

    more_info = "https://hacs.xyz/docs/publish/include#check-hacs-manifest"

    async def async_validate(self) -> None:
        """Validate the repository."""
        if RepositoryFile.HACS_JSON not in [x.filename for x in self.repository.tree]:
            raise ValidationException(f"The repository has no '{RepositoryFile.HACS_JSON}' file")

        content = await self.repository.async_get_hacs_json_content(self.repository.ref)
        if content is None:
            raise ValidationException(f"Could not download '{RepositoryFile.HACS_JSON}'")

        try:
            rawhacsjson = json_loads(content)
        except ValueError as exception:
            raise ValidationException(
                f"'{RepositoryFile.HACS_JSON}' contains invalid JSON"
            ) from exception

        try:
            hacsjson = HacsManifest.from_dict(HACS_MANIFEST_JSON_SCHEMA(rawhacsjson))
        except Invalid as exception:
            self.repository.logger.warning(
                "HACS JSON validation failed for: %s",
                rawhacsjson,
            )
            raise ValidationException(humanize_error(rawhacsjson, exception)) from exception

        if self.repository.data.category == HacsCategory.INTEGRATION:
            if hacsjson.zip_release and not hacsjson.filename:
                raise ValidationException("zip_release is True, but filename is not set")
