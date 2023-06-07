import traceback

class TaskError(Exception):
    """
    Wrap and stringify exceptions to safely marshall them across processes.
    """
    exception: Exception
    formatted: str

    def __init__(self, ex: Exception):
        self.exception = ex
        self.formatted = ''.join(traceback.format_exception(type(ex), ex, ex.__traceback__))
    def __str__(self):
        return '%s\n%s' % (Exception.__str__(self), self.formatted)
