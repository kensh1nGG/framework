"""Объектная модель ПР3. Это классы Python, не Django ORM."""

from abc import ABC, abstractmethod
from datetime import date
from math import isfinite

from planning import estimate_minutes


class Entity(ABC):
    """Общий контракт сериализации объектов предметной области."""

    def __init__(self, entity_id: int) -> None:
        if type(entity_id) is not int or entity_id <= 0:
            raise ValueError("Идентификатор должен быть положительным.")
        self.id = entity_id

    @abstractmethod
    def to_dict(self) -> dict:
        """Получить запись для JSON."""

    def __str__(self) -> str:
        return f"{type(self).__name__} #{self.id}"


class Route(Entity):
    def __init__(
        self,
        entity_id: int,
        name: str,
        region: str,
        distance_km: float,
        max_people: int,
        difficulty: str = "лёгкий",
        is_open: bool = True,
        description: str = "",
    ) -> None:
        super().__init__(entity_id)
        if not name.strip() or not region.strip():
            raise ValueError("Укажите название и регион.")
        if type(max_people) is not int or max_people <= 0:
            raise ValueError("Лимит группы должен быть положительным.")
        if type(is_open) is not bool:
            raise ValueError("Признак доступности должен быть bool.")
        self.name = name.strip()
        self.region = region.strip()
        self.distance_km = distance_km
        self.max_people = max_people
        self.difficulty = difficulty
        self.is_open = is_open
        self.description = description

    @property
    def distance_km(self) -> float:
        return self._distance_km

    @distance_km.setter
    def distance_km(self, value: float) -> None:
        if not isfinite(value) or value <= 0:
            raise ValueError("Длина должна быть конечной и положительной.")
        self._distance_km = float(value)

    def is_suitable(self, max_distance: float, people: int) -> bool:
        return (
            self.is_open
            and self.distance_km <= max_distance
            and self.max_people >= people > 0
        )

    def walking_minutes(self, speed_kmh: float = 4.0) -> int:
        return estimate_minutes(self.distance_km, speed_kmh)

    def __str__(self) -> str:
        return f"{self.name} / {self.region} / {self.distance_km:g} км"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "region": self.region,
            "distance_km": self.distance_km,
            "max_people": self.max_people,
            "difficulty": self.difficulty,
            "is_open": self.is_open,
            "description": self.description,
        }

    @classmethod
    def from_dict(cls, record: dict) -> "Route":
        return cls(
            record["id"],
            record["name"],
            record["region"],
            record["distance_km"],
            record["max_people"],
            record.get("difficulty", "лёгкий"),
            record.get("is_open", True),
            record.get("description", ""),
        )


class Tourist(Entity):
    def __init__(self, entity_id: int, name: str, email: str) -> None:
        super().__init__(entity_id)
        if not name.strip() or "@" not in email:
            raise ValueError("Укажите имя и корректный email.")
        self.name = name.strip()
        self.email = email.strip()

    def __str__(self) -> str:
        return f"{self.name} <{self.email}>"

    def to_dict(self) -> dict:
        return {"id": self.id, "name": self.name, "email": self.email}

    @classmethod
    def from_dict(cls, record: dict) -> "Tourist":
        return cls(record["id"], record["name"], record["email"])


class Trip(Entity):
    def __init__(
        self,
        entity_id: int,
        route_id: int,
        tourist_id: int,
        trip_date: date,
        people: int,
        is_cancelled: bool = False,
    ) -> None:
        super().__init__(entity_id)
        if type(people) is not int or people <= 0:
            raise ValueError("Размер группы должен быть положительным.")
        if route_id <= 0 or tourist_id <= 0:
            raise ValueError("Некорректная ссылка на маршрут или туриста.")
        if type(is_cancelled) is not bool:
            raise ValueError("Признак отмены должен быть bool.")
        self.route_id = route_id
        self.tourist_id = tourist_id
        self.date = trip_date
        self.people = people
        self.is_cancelled = is_cancelled

    @property
    def is_active(self) -> bool:
        return not self.is_cancelled

    def cancel(self) -> None:
        self.is_cancelled = True

    def __str__(self) -> str:
        status = "отменён" if self.is_cancelled else "активен"
        return f"Поход #{self.id}, {self.date}, {self.people} чел., {status}"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "route_id": self.route_id,
            "tourist_id": self.tourist_id,
            "date": self.date.isoformat(),
            "people": self.people,
            "is_cancelled": self.is_cancelled,
        }

    @classmethod
    def from_dict(cls, record: dict) -> "Trip":
        return cls(
            record["id"],
            record["route_id"],
            record["tourist_id"],
            date.fromisoformat(record["date"]),
            record["people"],
            record.get("is_cancelled", False),
        )
