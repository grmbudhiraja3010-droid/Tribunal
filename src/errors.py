"""Errors that distinguish model content from transport and budget failures."""


class ModelOutputError(ValueError):
    def __init__(self, message='Malformed model output', raw_output=None):
        super().__init__(message)
        self.raw_output = raw_output


class RequestBudgetExceeded(RuntimeError):
    pass
