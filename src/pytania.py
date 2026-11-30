from abc import ABC, abstractmethod
from typing import Any
from src.wyjatki import (
    BrakOdpowiedziError,
    NieprawidlowaKonfiguracjaError,
    NieprawidlowaOdpowiedzError,
)

class Pytanie(ABC):
    """Abstrakcyjna klasa bazowa reprezentująca pojedyncze pytanie w ankiecie."""

    def __init__(self, tresc: str, kategoria: str = "Ogólne") -> None:
        if not tresc or not tresc.strip():
            raise NieprawidlowaKonfiguracjaError("Treść pytania nie może być pusta.")
        self._tresc: str = tresc.strip()
        self._kategoria: str = kategoria.strip() or "Ogólne"
        self._odpowiedz: Any = None

    @property
    def tresc(self) -> str:
        return self._tresc

    @property
    def kategoria(self) -> str:
        return self._kategoria

    @property
    def odpowiedz(self) -> Any:
        return self._odpowiedz

    def czy_odpowiedziano(self) -> bool:
        return self._odpowiedz is not None

    def ustaw_odpowiedz(self, wartosc: Any) -> None:
        """Waliduje i zapisuje odpowiedź użytkownika."""
        zwalidowana = self._waliduj_odpowiedz(wartosc)
        self._odpowiedz = zwalidowana

    def resetuj(self) -> None:
        self._odpowiedz = None

    @abstractmethod
    def _waliduj_odpowiedz(self, wartosc: Any) -> Any:
        """Sprawdza poprawność danych wejściowych dla konkretnego typu pytania."""

    @abstractmethod
    def oblicz_wplyw(self) -> float:
        """Zwraca zmianę przewidywanej długości życia w latach (np. +2.5 lub -4.0)."""

class PytanieABCD(Pytanie):
    """Pytanie jednokrotnego wyboru z predefiniowanymi opcjami (np. A, B, C, D)."""

    def __init__(
        self,
        tresc: str,
        opcje: dict[str, tuple[str, float]],
        kategoria: str = "Styl życia",
    ) -> None:
        super().__init__(tresc, kategoria)
        if len(opcje) < 2:
            raise NieprawidlowaKonfiguracjaError(
                "Pytanie ABCD musi zawierać co najmniej 2 opcje."
            )
        # Format: {"A": ("Opis opcji", wplyw_w_latach), ...}
        self._opcje: dict[str, tuple[str, float]] = {
            klucz.upper(): (opis, float(wplyw))
            for klucz, (opis, wplyw) in opcje.items()
        }

    @property
    def opcje(self) -> dict[str, tuple[str, float]]:
        return dict(self._opcje)

    def _waliduj_odpowiedz(self, wartosc: Any) -> str:
        if not isinstance(wartosc, str) or not wartosc.strip():
            raise NieprawidlowaOdpowiedzError("Wybierz jedną z dostępnych opcji (np. A, B).")
        klucz = wartosc.strip().upper()
        if klucz not in self._opcje:
            dostepne = ", ".join(self._opcje.keys())
            raise NieprawidlowaOdpowiedzError(
                f"Nieznana opcja '{wartosc}'. Dostępne opcje: {dostepne}."
            )
        return klucz

    def oblicz_wplyw(self) -> float:
        if not self.czy_odpowiedziano():
            raise BrakOdpowiedziError(f"Brak odpowiedzi na pytanie: '{self._tresc}'")
        _, wplyw = self._opcje[self._odpowiedz]
        return wplyw