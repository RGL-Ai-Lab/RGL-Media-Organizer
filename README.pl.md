![RGL Media Organizer](docs/banner.svg)

# RGL Media Organizer
[English](README.md) · [Licencja MIT](LICENSE)

Porządkowanie własnej biblioteki filmów i seriali na podstawie jednoznacznego roku lub numeru SxxExx. Dopasowanie napisów, struktura Movies/TV. Domyślnie wyłącznie plan JSON; nie zmienia źródeł.

    git clone https://github.com/RGL-Ai-Lab/RGL-Media-Organizer.git
    cd RGL-Media-Organizer
    python3 media_organizer.py /sciezka/zrodlo /sciezka/nowa-biblioteka

Po weryfikacji planu dodaj --copy. Katalog docelowy musi być nowy i niezależny od źródła, a jego rodzic musi istnieć. Program kopiuje bez nadpisywania i sprawdza SHA-256. Nigdy nie usuwa oryginałów. Kolizje blokują wykonanie, niejednoznaczne pliki są raportowane, a przerwana kopia pozostawia znacznik .RGL_INCOMPLETE. Potrzeba odpowiedniej ilości wolnego miejsca.

Python 3.9+, bez dodatkowych bibliotek. Pracuj na stabilnym lokalnym systemie plików. Wersja 0.1.0 nie pobiera filmów ani metadanych i nie rozpoznaje wszystkich konwencji nazewnictwa.

    python3 -m unittest -v
