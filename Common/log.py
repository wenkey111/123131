

class CustomLogger:
    def __init__(self):
        self.logger=logging.getLogger(__name__)

    def get_logger(self):
        return self.logger


logger=CustomLogger().get_logger()