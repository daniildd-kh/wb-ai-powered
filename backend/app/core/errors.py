class AppError(Exception):
    """Base application error for domain-level failures."""


class NotFoundError(AppError):
    """Raised when an entity is not found."""
