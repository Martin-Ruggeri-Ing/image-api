import logging
import sys
class LoggerConfig:
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
    def configure(self) -> logging.Logger:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter('%(asctime)s %(levelname)s %(name)s %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
        return self.logger
