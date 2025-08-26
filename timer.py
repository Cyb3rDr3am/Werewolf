# timer.py

import time


class TimerError(Exception):

    """A custom exception used to report errors in use of Timer class"""

class Timer:

    def __init__(self):

        self._start_time = None


    def start(self,fct,dure):

        """Start a new timer"""

        if self._start_time is not None:

            raise TimerError(f"Timer is running. Use .stop() to stop it")

        self._fct = fct
        self._dure = dure
        self._start_time = time.time()
    def stop(self):

        """Stop the timer, and report the elapsed time"""

        if self._start_time is None:
            raise TimerError(f"Timer is not running. Use .start() to start it")
        elapsed_time = time.time() - self._start_time
        print(f"elapsed time {elapsed_time}")
        self._start_time = None
    def update(self):
        if self._start_time is not None:
            elapsed_time = time.time() - self._start_time
            if elapsed_time >= self.dure:
                self.stop()
                self._fct()


