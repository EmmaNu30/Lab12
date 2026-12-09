from dataclasses import dataclass
import datetime


@dataclass
class Rotta:
    id: int
    id_magazzino1: int
    id_magazzino2: int
    distanza: float
    tipo_strada: str
    durata: datetime.time
    anno: int

    def __eq__(self, other):
        return isinstance(other, Rotta) and self.id == other.id

    def __hash__(self):
        return hash(self.id)