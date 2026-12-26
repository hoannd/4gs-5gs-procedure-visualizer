"""Resolve one variant for a preview, without a build."""

from psim_core.authoring.content_build import build_variant
from psim_core.authoring.usecases.validate_content_use_case import (
    ContentReport,
    ValidateContentUseCase,
)
from psim_core.model.errors import NotFoundError
from psim_core.model.scenario import BuiltVariant


class PreviewVariantUseCase:
    """Give an author the same data that the renderer will draw."""

    def __init__(self, validate: ValidateContentUseCase) -> None:
        """Take the check, which always runs first."""
        self._validate = validate

    def execute(
        self, variant: str
    ) -> tuple[ContentReport, BuiltVariant | None]:
        """Return the findings, and the variant if there is no error.

        Raises:
            NotFoundError: The content has no such variant.
        """
        report = self._validate.execute()
        if report.has_errors:
            return report, None
        file = report.content.map_variants().get(variant)
        if file is None:
            raise NotFoundError(f"the content has no variant {variant}")
        return report, build_variant(report.content, file.model, "preview")
