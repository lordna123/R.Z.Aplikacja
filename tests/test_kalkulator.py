import pytest
from src.kalkulator import KalkulatorDlugosciZycia, stworz_domyslna_ankiete
from src.pytania import (
    PytanieABCD,
    PytanieSuwak,
    PytanieWpisanieWartosci,
)
from src.wyjatki import (
    BrakOdpowiedziError,
    NieprawidlowaKonfiguracjaError,
    NieprawidlowaOdpowiedzError,
)


# --- TESTY PYTANIA ABCD ---

def test_pytanie_abcd_poprawna_odpowiedz_i_wplyw():
    p = PytanieABCD(
        "Czy palisz?",
        {"A": ("Nie", 2.5), "B": ("Tak", -5.0)},
    )
    p.ustaw_odpowiedz("a")  # sprawdzenie niewrażliwości na wielkość liter
    assert p.odpowiedz == "A"
    assert p.oblicz_wplyw() == 2.5


def test_pytanie_abcd_bledna_opcja_rzuca_wyjatek():
    p = PytanieABCD("Wybierz", {"A": ("Opcja 1", 1.0), "B": ("Opcja 2", -1.0)})
    with pytest.raises(NieprawidlowaOdpowiedzError):
        p.ustaw_odpowiedz("C")


def test_pytanie_abcd_brak_odpowiedzi_rzuca_wyjatek():
    p = PytanieABCD("Wybierz", {"A": ("Opcja 1", 1.0), "B": ("Opcja 2", -1.0)})
    with pytest.raises(BrakOdpowiedziError):
        p.oblicz_wplyw()


def test_pytanie_abcd_za_malo_opcji_rzuca_wyjatek():
    with pytest.raises(NieprawidlowaKonfiguracjaError):
        PytanieABCD("Za mało", {"A": ("Tylko jedna", 0.0)})


# --- TESTY PYTANIA Z WPISANIEM WARTOŚCI ---

def test_pytanie_wpisanie_wartosci_tryb_odchylenia():
    p = PytanieWpisanieWartosci(
        "Sen",
        min_wartosc=2.0,
        max_wartosc=16.0,
        wartosc_optymalna=8.0,
        wspolczynnik=1.5,
        tryb_odchylenia=True,
    )
    p.ustaw_odpowiedz("6,0")  # obsługa przecinka
    assert p.oblicz_wplyw() == pytest.approx(-3.0)


def test_pytanie_wpisanie_wartosci_tryb_liniowy_i_brzegowe():
    p = PytanieWpisanieWartosci(
        "Warzywa",
        min_wartosc=0.0,
        max_wartosc=10.0,
        wartosc_optymalna=3.0,
        wspolczynnik=0.5,
        tryb_odchylenia=False,
    )
    p.ustaw_odpowiedz(0.0)  # dolna granica
    assert p.oblicz_wplyw() == pytest.approx(-1.5)
    p.ustaw_odpowiedz(10.0)  # górna granica
    assert p.oblicz_wplyw() == pytest.approx(3.5)


@pytest.mark.parametrize("bledna_wartosc", ["abc", "", None, True, -1.0, 25.0])
def test_pytanie_wpisanie_wartosci_bledne_dane(bledna_wartosc):
    p = PytanieWpisanieWartosci("Test", 0.0, 10.0, 5.0, 1.0)
    with pytest.raises(NieprawidlowaOdpowiedzError):
        p.ustaw_odpowiedz(bledna_wartosc)


# --- TESTY PYTANIA SUWAK ---

def test_pytanie_suwak_poprawna_wartosc():
    p = PytanieSuwak("Sport", min_wartosc=0, max_wartosc=7, wartosc_neutralna=2, wspolczynnik=1.0)
    p.ustaw_odpowiedz(5)
    assert p.oblicz_wplyw() == 3.0


def test_pytanie_suwak_poza_zakresem():
    p = PytanieSuwak("Sport", min_wartosc=0, max_wartosc=7, wartosc_neutralna=2, wspolczynnik=1.0)
    with pytest.raises(NieprawidlowaOdpowiedzError):
        p.ustaw_odpowiedz(8)


def test_pytanie_suwak_bledna_konfiguracja():
    with pytest.raises(NieprawidlowaKonfiguracjaError):
        PytanieSuwak("Błąd", min_wartosc=10, max_wartosc=5, wartosc_neutralna=7, wspolczynnik=1.0)


# --- TESTY KALKULATORA (KOMPOZYCJA I POLIMORFIZM) ---

def test_kalkulator_oblicza_sume_polimorficznie():
    kalk = KalkulatorDlugosciZycia(bazowa_dlugosc_zycia=80.0)
    p1 = PytanieABCD("P1", {"A": ("Tak", 3.0), "B": ("Nie", -2.0)}, kategoria="Kat1")
    p2 = PytanieWpisanieWartosci("P2", 0, 10, 5, 1.0, kategoria="Kat2")
    p3 = PytanieSuwak("P3", 1, 5, 3, -1.0, kategoria="Kat1")

    kalk.dodaj_pytanie(p1)
    kalk.dodaj_pytanie(p2)
    kalk.dodaj_pytanie(p3)

    p1.ustaw_odpowiedz("A")  # +3.0
    p2.ustaw_odpowiedz(7)    # +2.0
    p3.ustaw_odpowiedz(5)    # -2.0

    assert kalk.oblicz_przewidywana_dlugosc() == 83.0
    assert kalk.generuj_podsumowanie_kategorii() == {"Kat1": 1.0, "Kat2": 2.0}


def test_kalkulator_minimalny_prog_zycia():
    kalk = KalkulatorDlugosciZycia(bazowa_dlugosc_zycia=10.0)
    p = PytanieABCD("P", {"A": ("A", -50.0), "B": ("B", 0.0)})
    p.ustaw_odpowiedz("A")
    kalk.dodaj_pytanie(p)
    assert kalk.oblicz_przewidywana_dlugosc() == 1.0


def test_kalkulator_brak_odpowiedzi_przerywa_obliczenia():
    kalk = stworz_domyslna_ankiete()
    assert len(kalk.pobierz_nieodpowiedziane()) == 6
    with pytest.raises(BrakOdpowiedziError):
        kalk.oblicz_przewidywana_dlugosc()