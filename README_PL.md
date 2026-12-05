# AyoUP 1.9.0

**Wielosilnikowe narzędzie do powiększania obrazów za pomocą AI dla Linuksa**

[English version](README.md) · [Ekosystem Ayo](https://klucznik26.github.io/AyoWWW/)

AyoUP powiększa fotografie, ilustracje i obrazy generowane przez AI, wykorzystując zgodne silniki NCNN/Vulkan. Łączy automatyczny dobór skalowania, regulację rekonstrukcji, przetwarzanie wsadowe i konfigurowalny interfejs Qt. Obrazy są przetwarzane lokalnie; połączenie z internetem jest potrzebne do pobierania nowych silników.

![AyoUP 1.9.0 — Czerń i szmaragd](screenshots/1.9.0/emerald.webp)

## Nowości w wersji 1.9.0

- Przeprojektowany interfejs, siedem motywów, karbonowy panel boczny, animowany wachlarz zdjęć, karty plików i animowana sygnatura AyoUP.
- Porównanie obrazu przed i po skalowaniu oraz rozszerzający się obszar podglądu.
- Skale docelowe **×2, ×3, ×4 i ×8**, z preferowaniem skal natywnych modelu.
- Menedżer silników umożliwiający pobieranie pakietów, instalowanie zaufanych archiwów ZIP i sprawdzanie zgodności.
- Regulacja redukcji szumów, siły rekonstrukcji szczegółów i opcjonalna ochrona kolorystyki.
- Zatrzymywanie i wznawianie kolejki pomiędzy obrazami, bez powtarzania ukończonych zadań.
- 49 języków interfejsu oraz automatyczne testy kompletności tłumaczeń.
- Modułowy rdzeń, niezależne komponenty GUI i publiczne API przygotowane z myślą o przyszłym AyoHUB.

## Galeria interfejsu

| Ciemny | Jasny |
| :---: | :---: |
| ![Ciemny](screenshots/1.9.0/dark.webp) | ![Jasny](screenshots/1.9.0/light.webp) |
| **Kreatywny** | **Arktyczny** |
| ![Kreatywny](screenshots/1.9.0/creative.webp) | ![Arktyczny](screenshots/1.9.0/arctic.webp) |

<details>
<summary>Motyw systemowy</summary>

![Systemowy](screenshots/1.9.0/system.webp)

</details>

Siódmym dostępnym motywem jest Relaksacyjny.

<table>
<tr><th>Wybór spośród 49 języków</th><th>Ustawienia rekonstrukcji</th></tr>
<tr><td width="50%" valign="top"><img src="screenshots/1.9.0/languages.webp" alt="Wybór języka" width="440"></td><td width="50%" valign="top"><img src="screenshots/1.9.0/settings.webp" alt="Ustawienia jakości" width="440"></td></tr>
</table>

## Obsługiwane silniki

| Silnik | Możliwości |
| --- | --- |
| [Waifu2x](https://github.com/nihui/waifu2x-ncnn-vulkan) | Natywne ×2, redukcja szumów z odpowiednimi wagami |
| [Real-CUGAN](https://github.com/nihui/realcugan-ncnn-vulkan) | Natywne ×2/×3/×4 zależnie od wag, profile odszumiania |
| [Real-ESRGAN NCNN Vulkan](https://github.com/xinntao/Real-ESRGAN-ncnn-vulkan) | Oddzielne modele fotograficzne ×4 i anime-video |
| [Universal-NCNN-Upscaler](https://github.com/TNTwise/Universal-NCNN-Upscaler) | Rozpoznawane rodziny wag, w tym LSDIR ×4 |

AyoUP dobiera przebieg skalowania na podstawie faktycznie zainstalowanych wag. Nie każdy model obsługuje natywnie każdą skalę docelową; np. ×8 może wymagać kilku przebiegów i zmiany rozdzielczości obrazu pośredniego.

Przycisk **+** obok listy silników otwiera menedżer. Przed instalacją w GUI sprawdzana jest architektura programu, obecność par wag oraz wynik próbnego skalowania obrazu 64 × 64 piksele dla każdej rozpoznanej skali natywnej. Katalog korzysta z ustalonych wersji pakietów. Test zgodności uruchamia program z archiwum z uprawnieniami użytkownika, dlatego należy korzystać wyłącznie z zaufanych źródeł.

Dokumentacja: [instalator silników](docs/ENGINE_INSTALLER.md), [planowanie skalowania](docs/SCALE_PLANNER.md).

## Ustawienia jakości

| Opcja | Działanie |
| --- | --- |
| Redukcja szumów | Automatyczna, wyłączona, niska, średnia lub wysoka — zależnie od dostępnych wag |
| Siła rekonstrukcji | Mieszanie klasycznej interpolacji i wyniku AI w zakresie 0–100% |
| Ochrona oryginalnej kolorystyki | Opcjonalna, ograniczona korekcja globalnego przesunięcia barw bez przestrzennego rozmywania |

Domyślne wartości zachowują standardowe działanie AI: automatyczny profil szumu, rekonstrukcja 100%, ochrona kolorystyki wyłączona. Korekcja barw nie gwarantuje lokalnej wierności kolorów ani profilu ICC. Parametry zostają zapamiętane dla całej rozpoczętej kolejki, również przy wznowieniu.

[Szczegóły algorytmów jakości](docs/QUALITY_SETTINGS.md).

## Instalacja i uruchomienie

Wymagania: Linux, Python 3.10+, PySide6 i działający sterownik Vulkan z kompatybilnym GPU. Katalog automatycznego pobierania jest przeznaczony dla Linuksa x86-64. Przy dużych obrazach i skalowaniu ×8 należy zapewnić odpowiednią ilość RAM, VRAM i miejsca na pliki pośrednie.

```bash
git clone https://github.com/Klucznik26/Ayo-UP.git
cd Ayo-UP
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install PySide6
python3 AyoUp.py
```

W programie kliknij **+**, wybierz silnik i zainstaluj go z katalogu lub z zaufanego archiwum ZIP. Nie są wymagane uprawnienia administratora.

Alternatywny instalator terminalowy (przy zamkniętym AyoUP):

```bash
python3 -m core.up_install_engines all
```

Instalator terminalowy wykonuje kontrolę struktury pakietu; graficzny menedżer dodatkowo przeprowadza rzeczywiste próbne skalowanie. Zewnętrzne programy i wagi zachowują własne warunki licencyjne.

Modele: `~/.local/share/ayo-up/models/`.
Ustawienia: `~/.config/ayo-up/settings.json`.

### Przetwarzanie

1. Otwórz pliki lub folder albo przeciągnij je na obszar podglądu.
2. Wybierz katalog zapisu, silnik i skalę.
3. Opcjonalnie ustaw jakość rekonstrukcji w oknie ustawień.
4. Uruchom kolejkę. Zatrzymanie kończy bieżący obraz, a wznowienie kontynuuje pozostałe zadania.
5. Wybierz przetworzony obraz, aby porównać oryginał z wynikiem.

Obsługiwane rozszerzenia wejściowe: PNG, JPG, JPEG i WebP. Foldery są przeszukiwane rekurencyjnie. Pliki wynikowe otrzymują przyrostek np. `_AUPx4` i są publikowane dopiero po poprawnym zakończeniu przetwarzania. Wstrzymana kolejka pozostaje w pamięci, nie jest przywracana po zamknięciu programu.

## Lokalizacja i architektura

49 języków, po 143 klucze w każdym słowniku. Pełny wykaz znajduje się w [angielskim README](README.md#supported-languages-49). Niektóre systemowe napisy Qt zależą od dostępnych pakietów tłumaczeń, a diagnostyka zewnętrznych silników może pozostać w języku oryginalnym. Naturalność tłumaczeń wymaga także oceny rodzimych użytkowników.

Python, PySide6, Qt Widgets, Qt Quick/QML oraz zewnętrzne silniki NCNN/Vulkan. Moduły `UpCore`, `UpEngineManager`, `QualityOptions`, `UpQualitySettingsUI` i niezależne panele GUI są udostępniane przez `ayoup_api.py`.

Dokumentacja: [API modułowe](docs/MODULAR_WORKSPACE.md), [tłumaczenia](docs/TRANSLATIONS.md).

Testy regresji bez GPU:

```bash
python3 -m compileall -q ayoup_api.py config core gui tests
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software python3 -m unittest discover -s tests -p 'test_*.py' -v
```

Testy obejmują syntetyczne pakiety silników, cykl życia kolejki, planowanie skalowania, przetwarzanie jakości i spójność tłumaczeń. Niezależnie należy sprawdzić rzeczywiste działanie GPU i jakość obrazów.

## Ekosystem Ayo

- [AyoARCHI](https://github.com/Klucznik26/AyoARCHI) — przeglądanie obrazów w archiwach bez rozpakowywania.
- [AyoCONVERT](https://github.com/Klucznik26/AyoCONVERT) — konwersja formatów obrazów.
- [AyoSORT](https://github.com/Klucznik26/AyoSORT) — organizowanie obrazów.
- [AyoMONITOR](https://github.com/Klucznik26/AyoMONITOR) — monitorowanie zasobów systemu.
- **AyoHUB** — planowane wspólne środowisko integrujące niezależne aplikacje Ayo.

[Więcej projektów Ayo](https://klucznik26.github.io/AyoWWW/)
