from dataclasses import dataclass
from datetime import datetime

from psycopg.rows import TupleRow


@dataclass
class Product:
    id: str
    name: str
    description: float
    unit_of_measure: str
    quantity: float
    created_at: int
    updated_at: int
    manufacturer: str
    manufacturer_country: str | None = None

    @classmethod
    def from_db_row(cls, row: TupleRow):
        print(row)
        return cls(
            id=row[0],
            name=row[1],
            description=row[2],
            quantity=row[3],
            unit_of_measure=row[4],
            manufacturer=row[5],
            manufacturer_country=row[6],
            created_at=row[7].timestamp(),
            updated_at=row[8].timestamp(),
        )

    def to_typesense_document(self):
        return {
            "id": self.id,
            "name": self.name,
            "manufacturer": self.manufacturer,
        }

    def __repr__(self):
        return f"[ID:{self.id}, name:{self.name}]"
