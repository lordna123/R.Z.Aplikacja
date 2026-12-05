from src.pytania import (
    Pytanie,
    PytanieABCD,
    PytanieSuwak,
    PytanieWpisanieWartosci,
)
from src.wyjatki import BrakOdpowiedziError, NieprawidlowaKonfiguracjaError


class KalkulatorDlugosciZycia:
    """Zarządza zestawem pytań (kompozycja) i wylicza prognozowaną długość życia."""

    MINIMALNA_DLUGOSC_ZYCIA = 1.0

    def __init__(self, bazowa_dlugosc_zycia: float = 80.0) -> None:
        if bazowa_dlugosc_zycia <= 0:
            raise NieprawidlowaKonfiguracjaError(
                "Bazowa długość życia musi być liczbą dodatnią."
            )
        self._bazowa_dlugosc_zycia: float = float(bazowa_dlugosc_zycia)
        self._pytania: list[Pytanie] = []

    @property
    def bazowa_dlugosc_zycia(self) -> float:
        return self._bazowa_dlugosc_zycia

    @property
    def pytania(self) -> list[Pytanie]:
        return list(self._pytania)

    def dodaj_pytanie(self, pytanie: Pytanie) -> None:
        if not isinstance(pytanie, Pytanie):
            raise NieprawidlowaKonfiguracjaError(
                "Do kalkulatora można dodać wyłącznie obiekt dziedziczący po klasie Pytanie."
            )
        self._pytania.append(pytanie)

    def oblicz_przewidywana_dlugosc(self) -> float:
        if not self._pytania:
            raise NieprawidlowaKonfiguracjaError("Ankieta nie zawiera żadnych pytań.")

        suma_wplywow = 0.0
        for pytanie in self._pytania:
            # Wywołanie polimorficzne - nie sprawdzamy typu podklasy
            suma_wplywow += pytanie.oblicz_wplyw()

        wynik = self._bazowa_dlugosc_zycia + suma_wplywow
        return round(max(self.MINIMALNA_DLUGOSC_ZYCIA, wynik), 1)

    def generuj_podsumowanie_kategorii(self) -> dict[str, float]:
        """Zwraca bilans lat w podziale na kategorie pytań."""
        podsumowanie: dict[str, float] = {}
        for pytanie in self._pytania:
            wplyw = pytanie.oblicz_wplyw()
            kat = pytanie.kategoria
            podsumowanie[kat] = round(podsumowanie.get(kat, 0.0) + wplyw, 1)
        return podsumowanie

    def pobierz_nieodpowiedziane(self) -> list[Pytanie]:
        return [p for p in self._pytania if not p.czy_odpowiedziano()]

    def resetuj_odpowiedzi(self) -> None:
        for pytanie in self._pytania:
            pytanie.resetuj()


def stworz_domyslna_ankiete() -> KalkulatorDlugosciZycia:
    """Buduje domyślny zestaw pytań z wykorzystaniem wszystkich podklas."""
    kalkulator = KalkulatorDlugosciZycia(bazowa_dlugosc_zycia=80.0)

    kalkulator.dodaj_pytanie(
        PytanieABCD(
            tresc="1. Jak wygląda Twój stosunek do palenia wyrobów tytoniowych?",
            opcje={
                "A": ("Nigdy nie paliłem/am", 2.0),
                "B": ("Rzuciłem/am ponad 5 lat temu", 0.5),
                "C": ("Palę okazjonalnie", -4.0),
                "D": ("Palę codziennie", -9.0),
            },
            kategoria="Używki",
        )
    )

    kalkulator.dodaj_pytanie(
        PytanieABCD(
            tresc="2. Jak opisałbyś/opisałabyś swoją codzienną dietę?",
            opcje={
                "A": ("Zbilansowana, dużo warzyw i ryb", 3.0),
                "B": ("Przeciętna domowa kuchnia", 0.0),
                "C": ("Częsty fast-food i słodzone napoje", -3.5),
                "D": ("Głównie żywność wysokoprzetworzona", -6.0),
            },
            kategoria="Dieta",
        )
    )

    kalkulator.dodaj_pytanie(
        PytanieWpisanieWartosci(
            tresc="3. Ile godzin dziennie średnio śpisz?",
            min_wartosc=2.0,
            max_wartosc=16.0,
            wartosc_optymalna=7.5,
            wspolczynnik=1.2,
            jednostka="godz.",
            tryb_odchylenia=True,
            kategoria="Regeneracja",
        )
    )

    kalkulator.dodaj_pytanie(
        PytanieWpisanieWartosci(
            tresc="4. Ile wynosi Twoje obecne BMI (wskaźnik masy ciała)?",
            min_wartosc=12.0,
            max_wartosc=60.0,
            wartosc_optymalna=22.0,
            wspolczynnik=0.35,
            jednostka="kg/m²",
            tryb_odchylenia=True,
            kategoria="Zdrowie fizyczne",
        )
    )

    kalkulator.dodaj_pytanie(
        PytanieSuwak(
            tresc="5. Ile dni w tygodniu uprawiasz umiarkowany lub intensywny sport?",
            min_wartosc=0,
            max_wartosc=7,
            wartosc_neutralna=2.0,
            wspolczynnik=0.8,
            etykieta_min="0 dni (brak)",
            etykieta_max="7 dni (codziennie)",
            kategoria="Aktywność fizyczna",
        )
    )

    kalkulator.dodaj_pytanie(
        PytanieSuwak(
            tresc="6. Jak oceniasz swój codzienny poziom stresu (1 - brak, 10 - skrajny)?",
            min_wartosc=1,
            max_wartosc=10,
            wartosc_neutralna=4.0,
            wspolczynnik=-0.7,
            etykieta_min="1 (pełen spokój)",
            etykieta_max="10 (ciągły stres)",
            kategoria="Zdrowie psychiczne",
        )
    )

    return kalkulator