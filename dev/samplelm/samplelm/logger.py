from __future__ import annotations
from collections import defaultdict
import functools, logging, os, sys, time, typing
from . import parameters as p, utils


# Capture log records
class CaptureHandler(logging.Handler):
    records: typing.List[logging.LogRecord]

    def __init__(self):
        super().__init__()
        self.records = list()

    def emit(self, record: logging.LogRecord):
        self.records.append(record)


# Track BpSdk operator stats
class SdkTrackerHandler(logging.Handler):
    _start: typing.Dict[str, float]
    timings: typing.DefaultDict[str, float] # Total time spent inside the operator
    counts: typing.DefaultDict[str, int] # Total number of times called

    def __init__(self):
        super().__init__()
        self._start = dict()
        self.timings = defaultdict(lambda: 0.0)
        self.counts = defaultdict(lambda: 0)

    def emit(self, record: logging.LogRecord):
        msg = record.msg
        if msg.endswith(": start"):
            operator = msg[:msg.find(": ")]
            self.counts[operator] += 1
            self._start[operator] = record.created
        elif msg.endswith(": finished"):
            operator = msg[:msg.find(": ")]
            self.timings[operator] += record.created - self._start[operator]
            del self._start[operator]

    def save_to_file(self, file_path: str):
        # Collect all unique keys
        operators = set(self.counts.keys())
        for operator in self.timings.keys():
            operators.add(operator)
        for operator in self.counts.keys():
            operators.add(operator)

        if len(operators) > 0:
            with open(file_path, mode='w', encoding='utf-8') as fd:
                fd.write("TimeSpent,Count,Operator\n")
                records = sorted(((self.timings[operator], self.counts[operator], operator) for operator in operators), key=lambda record: record[0], reverse=True)
                for time_spent, count, operator in records:
                    fd.write(f"{time_spent},{count},{operator}\n")


# Filter out log records which indicate the start and finishing of the sdk operators
class SdkStartFinishedFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        if record.msg.endswith(': start') or record.msg.endswith(': finished'):
            return False
        return True


# Configure the log level for pipeline and bpsdk loggers
def setup(log_level: p.LogLevel):
    if log_level is p.LogLevel.DEBUG:
        level = logging.DEBUG
    elif log_level is p.LogLevel.INFO:
        level = logging.INFO
    elif log_level is p.LogLevel.WARN:
        level = logging.WARN
    elif log_level is p.LogLevel.ERROR:
        level = logging.ERROR
    else:
        raise ValueError(log_level)

    # Set the base log levels for all handlers
    # Log levels in the handlers don't matter if we filter them here
    root = logging.getLogger()
    root.setLevel(level)
    bpsdk = logging.getLogger('BPSDK12')
    bpsdk.setLevel(level)
    bpsdkbase = logging.getLogger('BPSDKBASE12')
    bpsdkbase.setLevel(level)

# Save the logging to processing.log in the logs_dir
def setup_file_handler(logs_dir: str):
    handler = logging.FileHandler(os.path.join(logs_dir, "processing.log"))
    handler.setLevel(logging.DEBUG)
    formatter = logging.Formatter('%(asctime)s.%(msecs)03dZ %(message)s', datefmt='%Y-%m-%dT%H:%M:%S')
    formatter.converter = time.gmtime
    handler.setFormatter(formatter)
    # Remove start/finished log messages
    handler.addFilter(SdkStartFinishedFilter('BPSDK12'))
    handler.addFilter(SdkStartFinishedFilter('BPSDKBASE12'))
    root = logging.getLogger()
    root.addHandler(handler)

# Print the logging to stderr
def setup_stream_handler(quiet: bool):
    handler = logging.StreamHandler(None if quiet else sys.stderr)
    # BPP captures stderr for their log viewer
    # Avoid printing too much to not overload it
    handler.setLevel(logging.INFO)
    handler.setFormatter(logging.Formatter('%(message)s'))
    # Remove start/finished log messages
    handler.addFilter(SdkStartFinishedFilter('BPSDK12'))
    handler.addFilter(SdkStartFinishedFilter('BPSDKBASE12'))
    root = logging.getLogger()
    root.addHandler(handler)

# Capture the log records
# Used to capture logs in multiprocessing context to emit them later
def setup_capture_handler() -> CaptureHandler:
    handler = CaptureHandler()
    handler.setLevel(logging.DEBUG)
    root = logging.getLogger()
    root.addHandler(handler)
    return handler

# Install sdk tracker looking for operation start and finished log records
# After processing can save a report to disk about what was found
def setup_sdk_tracker() -> SdkTrackerHandler:
    handler = SdkTrackerHandler()
    root = logging.getLogger()
    root.addHandler(handler)
    return handler

# Emit captured log records
def call_handlers(records: typing.List[logging.LogRecord]):
    root = logging.getLogger()
    for record in records:
        root.callHandlers(record)

# Clean up all changes to the global logging state
def teardown():
    # Is this even correct, I've no idea!
    # Just pray and hope it does something reasonable
    loggers = [
        logging.getLogger(),
        logging.getLogger('BPSDK12'),
        logging.getLogger('BPSDKBASE12'),
    ]
    for logger in loggers:
        for handler in logger.handlers:
            handler.close()
        # Avoid calling removeHandler/removeFilter in a loop
        # Just make sure the handlers are closed before removing them
        logger.handlers.clear()
        logger.filters.clear()

# Adds start/finished logging to the function
T = typing.TypeVar('T')
def track(func: T) -> T:
    fun = typing.cast(typing.Any, func)
    @functools.wraps(fun)
    def with_tracking(*args, **kwargs):
        log = logging.getLogger()
        log.debug(f"{fun.__module__}.{fun.__name__}: start")
        try:
            return fun(*args, **kwargs)
        finally:
            log.debug(f"{fun.__module__}.{fun.__name__}: finished")
    return typing.cast(T, with_tracking)

def log_psutil(output_dir: str):
    import psutil
    logical_cpus = psutil.cpu_count(logical=True)
    phys_cpus = psutil.cpu_count(logical=False)
    vmem = psutil.virtual_memory()
    diskusage = psutil.disk_usage(output_dir)
    log = logging.getLogger()
    hfs = utils.human_file_size
    log.info("##[startsection] Psutil")
    log.info("cpu_count:")
    log.info(f"  logical={logical_cpus}")
    log.info(f"  phys={phys_cpus}")
    log.info("virtual_memory:")
    log.info(f"  total={hfs(vmem.total)}")
    log.info(f"  available={hfs(vmem.available)}")
    log.info(f"  percent={vmem.percent}")
    log.info(f"  used={hfs(vmem.used)}")
    log.info(f"  free={hfs(vmem.free)}")
    log.info(f"disk_usage('{output_dir}'):")
    log.info(f"  total={hfs(diskusage.total)}")
    log.info(f"  used={hfs(diskusage.used)}")
    log.info(f"  free={hfs(diskusage.free)}")
    log.info(f"  percent={diskusage.percent}")
    log.info("##[endsection]\n")
