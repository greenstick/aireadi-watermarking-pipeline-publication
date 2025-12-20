from typing import Optional, Tuple, Any


class WrappingException(BaseException):
    def __init__(self, wrapped: BaseException):
        if isinstance(wrapped, BaseException):
            self.etype = wrapped.__class__.__name__
            self.message = f"{self.etype}: {str(wrapped)}"
        else:
            self.etype = None
            self.message = wrapped

    def __str__(self):
        return self.message

    def __repr__(self):
        return self.message


class QueryFailedError(WrappingException):

    def __init__(
        self, wrapped: BaseException, query: str, args: Optional[Tuple[Any]] = None
    ):
        super().__init__(wrapped)
        self.query = query
        self.args = args


class DatabaseConnectionError(WrappingException):

    def __init__(self, wrapped: BaseException, conn_string: Optional[str]):
        super().__init__(wrapped)
        self.conn_string = conn_string


class QueryResultError(WrappingException):

    def __init__(self, wrapped: BaseException):
        super().__init__(wrapped)


class ResourceError(WrappingException):

    def __init__(self, wrapped: BaseException):
        super().__init__(wrapped)
