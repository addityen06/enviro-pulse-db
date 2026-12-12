class PipelineError(Exception):
    """
    Base exception for all data pipeline failures.
    """
class ExtractionError(PipelineError):
    """
    Raised when an API, CSV or XML source cannot be read.
    """
class DataValidationError(PipelineError):
    """
    Raised when a record fails schema or business rules.
    """

