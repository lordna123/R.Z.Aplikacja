import customtkinter as ctk
from src.kalkulator import stworz_domyslna_ankiete
from src.pytania import (
    Pytanie,
    PytanieABCD,
    PytanieSuwak,
    PytanieWpisanieWartosci,
)
from src.wyjatki import BladAplikacjiError


class AplikacjaDlugoscZycia(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Kalkulator Przewidywanej Długości Życia")
        self.geometry("760x720")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.kalkulator = stworz_domyslna_ankiete()
        self.kontrolki: list[tuple[Pytanie, ctk.Variable]] = []

        self._zbuduj_interfejs()

    def _zbuduj_interfejs(self) -> None:
        naglowek = ctk.CTkLabel(
            self,
            text="Kalkulator Przewidywanej Długości Życia",
            font=ctk.CTkFont(size=22, weight="bold"),
        )
        naglowek.pack(pady=(18, 4))

        podtytul = ctk.CTkLabel(
            self,
            text=f"Wartość bazowa: {self.kalkulator.bazowa_dlugosc_zycia:.0f} lat. Odpowiedz na poniższe pytania:",
            font=ctk.CTkFont(size=13),
            text_color="gray75",
        )
        podtytul.pack(pady=(0, 12))

        self.scroll_frame = ctk.CTkScrollableFrame(self, width=700, height=460)
        self.scroll_frame.pack(padx=20, pady=5, fill="both", expand=True)

        for pytanie in self.kalkulator.pytania:
            self._renderuj_pytanie(pytanie)

        self.etykieta_wyniku = ctk.CTkLabel(
            self,
            text="Uzupełnij wszystkie odpowiedzi i kliknij przycisk poniżej.",
            font=ctk.CTkFont(size=15, weight="bold"),
            wraplength=680,
        )
        self.etykieta_wyniku.pack(pady=(12, 8))

        ramka_przyciskow = ctk.CTkFrame(self, fg_color="transparent")
        ramka_przyciskow.pack(pady=(0, 18))

        btn_oblicz = ctk.CTkButton(
            ramka_przyciskow,
            text="Oblicz długość życia",
            command=self._oblicz_wynik,
            width=200,
            height=38,
        )
        btn_oblicz.pack(side="left", padx=10)

        btn_reset = ctk.CTkButton(
            ramka_przyciskow,
            text="Wyczyść",
            command=self._resetuj_formularz,
            fg_color="gray35",
            hover_color="gray25",
            width=120,
            height=38,
        )
        btn_reset.pack(side="left", padx=10)

    def _renderuj_pytanie(self, pytanie: Pytanie) -> None:
        karta = ctk.CTkFrame(self.scroll_frame)
        karta.pack(fill="x", padx=8, pady=8)

        tytul = ctk.CTkLabel(
            karta,
            text=f"[{pytanie.kategoria}] {pytanie.tresc}",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
            wraplength=640,
            justify="left",
        )
        tytul.pack(fill="x", padx=14, pady=(10, 6))

        if isinstance(pytanie, PytanieABCD):
            zmienna = ctk.StringVar(value="")
            for klucz, (opis, _) in pytanie.opcje.items():
                rb = ctk.CTkRadioButton(
                    karta,
                    text=f"{klucz}) {opis}",
                    variable=zmienna,
                    value=klucz,
                )
                rb.pack(anchor="w", padx=24, pady=3)
            ctk.CTkLabel(karta, text="", height=4).pack()
            self.kontrolki.append((pytanie, zmienna))

        elif isinstance(pytanie, PytanieWpisanieWartosci):
            wiersz = ctk.CTkFrame(karta, fg_color="transparent")
            wiersz.pack(fill="x", padx=24, pady=(2, 12))

            zmienna = ctk.StringVar(value="")
            pole = ctk.CTkEntry(
                wiersz,
                textvariable=zmienna,
                width=140,
                placeholder_text=f"{pytanie.min_wartosc:g} - {pytanie.max_wartosc:g}",
            )
            pole.pack(side="left")

            info = ctk.CTkLabel(
                wiersz,
                text=f" {pytanie.jednostka}  (zakres: {pytanie.min_wartosc:g} – {pytanie.max_wartosc:g})",
                text_color="gray75",
            )
            info.pack(side="left", padx=8)
            self.kontrolki.append((pytanie, zmienna))

        elif isinstance(pytanie, PytanieSuwak):
            start = (pytanie.min_wartosc + pytanie.max_wartosc) // 2
            zmienna = ctk.IntVar(value=start)

            wiersz = ctk.CTkFrame(karta, fg_color="transparent")
            wiersz.pack(fill="x", padx=24, pady=(2, 12))

            etykieta_val = ctk.CTkLabel(
                wiersz,
                text=f"Wybrano: {start}",
                font=ctk.CTkFont(weight="bold"),
                width=100,
            )
            etykieta_val.pack(side="right", padx=(10, 0))

            suwak = ctk.CTkSlider(
                wiersz,
                from_=pytanie.min_wartosc,
                to=pytanie.max_wartosc,
                number_of_steps=pytanie.max_wartosc - pytanie.min_wartosc,
                variable=zmienna,
                command=lambda val, lbl=etykieta_val: lbl.configure(
                    text=f"Wybrano: {int(round(val))}"
                ),
            )
            suwak.pack(side="left", fill="x", expand=True)
            self.kontrolki.append((pytanie, zmienna))

    def _oblicz_wynik(self) -> None:
        try:
            for pytanie, zmienna in self.kontrolki:
                pytanie.ustaw_odpowiedz(zmienna.get())

            wynik = self.kalkulator.oblicz_przewidywana_dlugosc()
            bilans = self.kalkulator.generuj_podsumowanie_kategorii()
            szczegoly = " | ".join(
                f"{kat}: {wplyw:+.1f} lat" for kat, wplyw in bilans.items()
            )
            self.etykieta_wyniku.configure(
                text=f"Prognozowana długość życia: {wynik:.1f} lat\n({szczegoly})",
                text_color="#4ADE80",
            )
        except BladAplikacjiError as blad:
            self.etykieta_wyniku.configure(
                text=f"Błąd danych: {blad}",
                text_color="#F87171",
            )

    def _resetuj_formularz(self) -> None:
        self.kalkulator.resetuj_odpowiedzi()
        for pytanie, zmienna in self.kontrolki:
            if isinstance(pytanie, PytanieSuwak):
                zmienna.set((pytanie.min_wartosc + pytanie.max_wartosc) // 2)
            else:
                zmienna.set("")
        self.etykieta_wyniku.configure(
            text="Formularz wyczyszczony. Wprowadź odpowiedzi.",
            text_color="white",
        )


if __name__ == "__main__":
    app = AplikacjaDlugoscZycia()
    app.mainloop()