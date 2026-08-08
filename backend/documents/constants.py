"""
Document domain constants.
"""
STATUS_UPLOADED = "uploaded"
STATUS_PROCESSING = "processing"
STATUS_INDEXED = "indexed"
STATUS_FAILED = "failed"

ALLOWED_EXTENSIONS = {".pdf", ".md", ".markdown", ".csv", ".txt"}
MAX_FILE_SIZE_BYTES = 25 * 1024 * 1024  # 25 MB
