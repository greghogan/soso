"""Report long phases with a terminal bar or periodic plain log lines."""
import sys
from threading import Event, Lock, Thread
import time


class Progress:
    def __init__(self, label, total=None, *, stream=None, interval=10):
        self.label, self.total = label, total
        self.stream = sys.stdout if stream is None else stream
        self.terminal = self.stream.isatty()
        self.interval = interval
        self.count = 0
        self.detail = ''
        self.lock = Lock()
        self.stop = Event()

    def __enter__(self):
        self.started = time.monotonic()
        self.render()
        self.worker = Thread(target=self.heartbeat, daemon=True)
        self.worker.start()
        return self

    def __exit__(self, exc_type, *_):
        self.stop.set()
        self.worker.join()
        self.render(final=True, failed=exc_type is not None)

    def heartbeat(self):
        while not self.stop.wait(self.interval):
            with self.lock:
                if time.monotonic() - self.last >= self.interval:
                    self.render()

    def advance(self, detail=''):
        with self.lock:
            self.count += 1
            self.detail = detail
            if self.terminal and time.monotonic() - self.last >= .2:
                self.render()

    def track(self, items):
        for item in items:
            yield item
            self.advance()

    def message(self, text):
        with self.lock:
            if self.terminal:
                self.stream.write('\r\x1b[2K')
            print(text, file=self.stream, flush=True)

    def render(self, *, final=False, failed=False):
        self.last = time.monotonic()
        status = f'{self.label}'
        if self.total is not None:
            if self.terminal:
                filled = 20 * self.count // self.total if self.total else 20
                status += ' [' + '#' * filled + '-' * (20 - filled) + ']'
            status += f' {self.count:,}/{self.total:,}'
        if self.detail:
            status += f' | {self.detail}'
        status += f' | {self.last - self.started:.1f}s'
        if failed:
            status += ' | stopped'
        prefix = '\r\x1b[2K' if self.terminal else ''
        print(prefix + status, end='\n' if final or not self.terminal else '', file=self.stream, flush=True)
