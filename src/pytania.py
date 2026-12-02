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

class PytanieWpisanieWartosci(Pytanie):
    """Pytanie otwarte wymagające wpisania liczby z określonego przedziału."""

    def __init__(
        self,
        tresc: str,
        min_wartosc: float,
        max_wartosc: float,
        wartosc_optymalna: float,
        wspolczynnik: float,
        jednostka: str = "",
        tryb_odchylenia: bool = False,
        kategoria: str = "Zdrowie",
    ) -> None:
        super().__init__(tresc, kategoria)
        if min_wartosc >= max_wartosc:
            raise NieprawidlowaKonfiguracjaError(
                "Wartość minimalna musi być mniejsza od maksymalnej."
            )
        if not (min_wartosc <= wartosc_optymalna <= max_wartosc):
            raise NieprawidlowaKonfiguracjaError(
                "Wartość optymalna musi mieścić się w przedziale [min, max]."
            )
        self._min_wartosc = float(min_wartosc)
        self._max_wartosc = float(max_wartosc)
        self._wartosc_optymalna = float(wartosc_optymalna)
        self._wspolczynnik = float(wspolczynnik)
        self._jednostka = jednostka
        self._tryb_odchylenia = tryb_odchylenia

    @property
    def min_wartosc(self) -> float:
        return self._min_wartosc

    @property
    def max_wartosc(self) -> float:
        return self._max_wartosc

    @property
    def jednostka(self) -> str:
        return self._jednostka

    def _waliduj_odpowiedz(self, wartosc: Any) -> float:
        if isinstance(wartosc, bool) or wartosc is None:
            raise NieprawidlowaOdpowiedzError("Wpisz poprawną wartość liczbową.")
        try:
            tekst = str(wartosc).strip().replace(",", ".")
            liczba = float(tekst)
        except ValueError as exc:
            raise NieprawidlowaOdpowiedzError(
                f"Wartość '{wartosc}' nie jest liczbą."
            ) from exc

        if not (self._min_wartosc <= liczba <= self._max_wartosc):
            raise NieprawidlowaOdpowiedzError(
                f"Wartość musi mieścić się w przedziale od {self._min_wartosc:g} do {self._max_wartosc:g}."
            )
        return liczba

    def oblicz_wplyw(self) -> float:
        if not self.czy_odpowiedziano():
            raise BrakOdpowiedziError(f"Brak odpowiedzi na pytanie: '{self._tresc}'")
        if self._tryb_odchylenia:
            return -abs(self._odpowiedz - self._wartosc_optymalna) * abs(self._wspolczynnik)
        return (self._odpowiedz - self._wartosc_optymalna) * self._wspolczynnik


class PytanieSuwak(Pytanie):
    """Pytanie z wyborem wartości na suwaku w dyskretnym przedziale całkowitym."""

    def __init__(
        self,
        tresc: str,
        min_wartosc: int,
        max_wartosc: int,
        wartosc_neutralna: float,
        wspolczynnik: float,
        etykieta_min: str = "Mało",
        etykieta_max: str = "Dużo",
        kategoria: str = "Nawyki",
    ) -> None:
        super().__init__(tresc, kategoria)
        if min_wartosc >= max_wartosc:
            raise NieprawidlowaKonfiguracjaError(
                "Minimum suwaka musi być mniejsze od maksimum."
            )
        self._min_wartosc = int(min_wartosc)
        self._max_wartosc = int(max_wartosc)
        self._wartosc_neutralna = float(wartosc_neutralna)
        self._wspolczynnik = float(wspolczynnik)
        self._etykieta_min = etykieta_min
        self._etykieta_max = etykieta_max

    @property
    def min_wartosc(self) -> int:
        return self._min_wartosc

    @property
    def max_wartosc(self) -> int:
        return self._max_wartosc

    @property
    def etykieta_min(self) -> str:
        return self._etykieta_min

    @property
    def etykieta_max(self) -> str:
        return self._etykieta_max

    def _waliduj_odpowiedz(self, wartosc: Any) -> int:
        if isinstance(wartosc, bool) or wartosc is None:
            raise NieprawidlowaOdpowiedzError("Ustaw wartość na suwaku.")
        try:
            liczba = int(round(float(wartosc)))
        except (ValueError, TypeError) as exc:
            raise NieprawidlowaOdpowiedzError(
                f"Nieprawidłowa wartość suwaka: '{wartosc}'."
            ) from exc

        if not (self._min_wartosc <= liczba <= self._max_wartosc):
            raise NieprawidlowaOdpowiedzError(
                f"Wartość suwaka musi być z zakresu {self._min_wartosc}–{self._max_wartosc}."
            )
        return liczba

    def oblicz_wplyw(self) -> float:
        if not self.czy_odpowiedziano():
            raise BrakOdpowiedziError(f"Brak odpowiedzi na pytanie: '{self._tresc}'")
        return (self._odpowiedz - self._wartosc_neutralna) * self._wspolczynnik