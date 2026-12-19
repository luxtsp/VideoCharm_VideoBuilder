from abc import ABC, abstractmethod
from typing import Any


class Converter(ABC):
    @abstractmethod
    def get_converted(self) -> Any:
        """Return the converted data."""
        ...
