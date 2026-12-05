"""Postmaster Plugin SDK (experimental): declarative manifests only."""
from .manifest import ManifestError, parse_manifest, permission_delta
__all__ = ["ManifestError", "parse_manifest", "permission_delta"]
