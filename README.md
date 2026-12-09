# team-sdn

Adaptacyjne odpytywanie statystyk przełączników w sieci SDN, oparte na algorytmie PayLess.
Interwał odpytywania τ zmienia się wraz z ruchem: wydłuża się, gdy ruch jest stabilny,
i skraca przy nagłych zmianach, ograniczając narzut monitorowania przy zachowaniu dokładności.

Projekt realizowany z wykorzystaniem kontrolera Ryu oraz emulatora Mininet.

## Topologia: 4 przełączniki, 9 hostów

```mermaid
graph TD
    s1(("s1 (rdzeń)"))
    s1 --- s2((s2))
    s1 --- s3((s3))
    s1 --- s4((s4))
    s2 --- h1 & h2 & h3
    s3 --- h4 & h5 & h6
    s4 --- h7 & h8 & h9

```

Ruch UDP (`iperf3`) generowany jest między hostami w trzech profilach: lokalnym w tle (`h1 → h2`), dynamicznym ze skokami przepływności (`h3 → h5`) oraz opóźnionym (`h2 → h9`). Łącze `s1–s2` (interfejs `s1-eth1`) przenosi zagregowany ruch międzygałęziowy.

## Struktura repozytorium

* `topology/` – definicja topologii Minineta i automatyzacja uruchamiania eksperymentu
* `scripts/` – skrypty pomocnicze (Docker, scenariusze ruchu `iperf3`, monitor przepływności)
* `results/` – wyniki eksperymentów (w przygotowaniu)

## Środowisko lokalne (Ryu, analiza, linter)

```sh
uv sync
uv run ryu-manager ryu.app.simple_monitor_13
uv run ruff check . && uv run ruff format .

```

## Mininet (Docker)

Mininet wymaga jądra Linuksa, dlatego uruchamiany jest w uprzywilejowanym kontenerze (na systemie Windows z poziomu terminala Ubuntu w WSL z obsługą X11/WSLg oraz uruchomionym Docker Desktop):

```sh
./scripts/docker-run.sh                 # uruchomienie powłoki wewnątrz kontenera

# wewnątrz kontenera (na hoście z aktywnym X11, aby mogły otworzyć się okna xterm):
ryu-manager ryu.app.simple_monitor_13 > /tmp/ryu.log 2>&1 &
python3 topology/topology.py

```

Skrypt uruchamia topologię połączoną ze zdalnym kontrolerem (`127.0.0.1:6653`), trzy przepływy UDP `iperf3`, okno nasłuchu `tcpdump` oraz sekundowy podgląd przepływności na interfejsie `s1-eth1`. Logi kontrolera Ryu można podglądać w osobnym terminalu poleceniem `tail -f /tmp/ryu.log`.

**Zamykanie i sprzątanie:**

* Zakończ sesję wpisując `exit` w konsoli `mininet>` — zamknie to wszystkie okna `xterm` i posprząta interfejsy sieciowe.
* Aby zatrzymać kontroler działający w tle, użyj `pkill -f ryu-manager`.
* Jeśli skrypt został przerwany nagle (np. przez `Ctrl+C`) i przy kolejnym starcie pojawia się błąd `RTNETLINK answers: File exists`, uruchom najpierw `mn -c`.

Katalogi `topology/`, `scripts/` oraz `results/` są zamontowane w kontenerze, więc zmiany w kodzie są widoczne bez przebudowywania obrazu (przebudowa jest wymagana wyłącznie po modyfikacji `Dockerfile`). Skrypt `scripts/docker-run.sh` automatycznie przekazuje zmienną `DISPLAY` oraz lokalne gniazdo X11, jeśli są dostępne.

## Powiązane prace

### PayLess (NOMS 2014)

> S. R. Chowdhury, M. F. Bari, R. Ahmed, R. Boutaba, "PayLess: A Low Cost Network Monitoring Framework for Software Defined Networks", IEEE/IFIP NOMS 2014.

PayLess to system monitorowania SDN wykorzystujący kontroler Floodlight. Dostosowuje częstotliwość zbierania statystyk OpenFlow do aktywności przepływów, ograniczając liczbę zapytań. W testach przeprowadzonych w Mininet autorzy uzyskali mniejszy narzut pomiarowy przy zachowaniu zbliżonej dokładności. W naszym projekcie wykorzystamy podobne podejście, ale będziemy monitorować porty i zmiany przepływności.

### OpenNetMon (NOMS 2014)

> N. L. M. van Adrichem, C. Doerr, F. A. Kuipers, *"OpenNetMon: Network Monitoring in OpenFlow Software-Defined Networks"*, IEEE/IFIP NOMS 2014. [Kod](https://github.com/TUDelftNAS/SDN-OpenNetMon)

OpenNetMon to moduł kontrolera POX, który dla każdego przepływu mierzy przepływność, straty pakietów i opóźnienie, korzystając wyłącznie ze standardowych wiadomości OpenFlow. Podobnie jak PayLess odpytuje switche adaptacyjnie: częściej, gdy ruch się zmienia, rzadziej, gdy jest stabilny. Autorzy pokazują też, że stały interwał nie nadąża za ruchem o charakterze burstów. Artykuł stanowi dla nas drugie, niezależne od PayLess uzasadnienie adaptacyjnego odpytywania switchy.