# conftest.py
import pytest

@pytest.fixture(autouse=True)
def local_storage_for_tests(settings, tmpdir):
    """
    Tests SHOULD NOT upload to MinIO.
    Force all FileField writes into local temp dir.
    """
    settings.DEFAULT_FILE_STORAGE = "django.core.files.storage.FileSystemStorage"

    media_root = tmpdir.join("media")
    
    # LocalPath mkdir does NOT support exist_ok, so guard manually
    if not media_root.check(dir=1):
        media_root.mkdir()

    settings.MEDIA_ROOT = str(media_root)
