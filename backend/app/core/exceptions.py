class AppException(Exception):
    """Base class for every application-raised error.

    Services raise these instead of FastAPI's HTTPException so the service
    layer stays HTTP-agnostic (see ARCHITECTURE.md §3). A single exception
    handler (core/exception_handlers.py) turns any AppException into a
    consistent {"detail", "error_code"} JSON response.
    """

    def __init__(self, message: str, error_code: str, status_code: int = 400) -> None:
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        super().__init__(message)


class NotFoundException(AppException):
    def __init__(self, message: str = "Resource not found", error_code: str = "NOT_FOUND") -> None:
        super().__init__(message, error_code, status_code=404)


class UnauthorizedException(AppException):
    def __init__(self, message: str = "Authentication required", error_code: str = "UNAUTHORIZED") -> None:
        super().__init__(message, error_code, status_code=401)


class ForbiddenException(AppException):
    def __init__(self, message: str = "You do not have access to this resource", error_code: str = "FORBIDDEN") -> None:
        super().__init__(message, error_code, status_code=403)


class ConflictException(AppException):
    def __init__(self, message: str = "Resource already exists", error_code: str = "CONFLICT") -> None:
        super().__init__(message, error_code, status_code=409)
