"""Postmaster Plugin SDK (experimental): declarative manifests only."""
from .manifest import ManifestError, parse_manifest, permission_delta
__all__ = ["ManifestError", "parse_manifest", "permission_delta"]

from .archive import ArchiveInspection, ArchiveInspectionError, inspect_plugin_zip
__all__ += ["ArchiveInspection", "ArchiveInspectionError", "inspect_plugin_zip"]
