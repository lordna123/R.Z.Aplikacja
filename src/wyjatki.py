class BladAplikacjiError(Exception):
    """Bazowy wyjątek dla wszystkich błędów domenowych aplikacji."""

class NieprawidlowaKonfiguracjaError(BladAplikacjiError):
    """Rzucany, gdy pytanie zostało utworzone z błędnymi parametrami (np. min >= max)."""

class NieprawidlowaOdpowiedzError(BladAplikacjiError):
    """Rzucany, gdy użytkownik poda wartość spoza zakresu lub w złym formacie."""

class BrakOdpowiedziError(BladAplikacjiError):
    """Rzucany przy próbie obliczenia wyniku przed udzieleniem odpowiedzi na pytanie."""

    