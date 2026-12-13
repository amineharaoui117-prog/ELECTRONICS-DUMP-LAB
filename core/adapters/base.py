from abc import ABC, abstractmethod

class ProgrammerAdapter(ABC):
    NAME = "unknown"
    VERSION = "0.1"
    SUPPORTED_DEVICES = []

    @abstractmethod
    def detect(self):
        pass

    def identify_chip(self, device):
        raise NotImplementedError("Chip identification not supported")

    def read(self, device, chip, output):
        raise NotImplementedError("Read not implemented")

    def write(self, device, chip, firmware):
        raise NotImplementedError("Write not implemented")

    def erase(self, device, chip):
        raise NotImplementedError("Erase not implemented")

    def verify(self, device, chip, firmware):
        raise NotImplementedError("Verify not implemented")
