class ManualUploadError(Exception):
    """Base exception for manual upload errors."""


class EmptyFileError(ManualUploadError):
    """Raised when an uploaded file is empty."""


class InvalidPDFError(ManualUploadError):
    """Raised when an uploaded file is not a valid PDF."""
    
class FileTooLargeError(ManualUploadError):
    """Raised when an uploaded file exceeds the maximum allowed size."""