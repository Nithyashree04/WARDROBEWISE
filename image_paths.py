
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"


def resolve_image_path(image_path):
    """
    Resolve clothing image paths on both Windows and Streamlit Cloud.

    Supports:
    - Existing absolute paths
    - Old Windows absolute paths stored in SQLite
    - Relative paths
    - Assets-relative paths
    """

    if not image_path:
        return None

    raw_path = str(image_path).strip()

    if not raw_path:
        return None

    # First, check whether the original path already exists.
    original = Path(raw_path)

    if original.is_file():
        return str(original.resolve())

    # Normalize Windows separators for cloud compatibility.
    normalized = raw_path.replace("\\", "/")

    # Recover the path relative to the assets folder.
    marker = "/assets/"

    if marker.lower() in normalized.lower():
        relative_path = normalized.split(marker, 1)[1]
        candidate = ASSETS_DIR / relative_path

        if candidate.is_file():
            return str(candidate.resolve())

    # Handle paths such as assets/uploads/photo.jpg.
    if normalized.lower().startswith("assets/"):
        candidate = BASE_DIR / normalized

        if candidate.is_file():
            return str(candidate.resolve())

    # Handle paths relative to the project directory.
    candidate = BASE_DIR / normalized

    if candidate.is_file():
        return str(candidate.resolve())

    # Handle paths relative to the assets directory.
    candidate = ASSETS_DIR / normalized

    if candidate.is_file():
        return str(candidate.resolve())

    return None
