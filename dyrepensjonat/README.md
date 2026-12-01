# Dyrepensjonat

**Student:** Viktoriia Protasova

En Flask-applikasjon for administrasjon av kjæledyrs opphold på et dyrepensjonat, med MySQL som database og et
HTML-grensesnitt på engelsk.

## Oppgave 1 – Opprett database og implementer datamodellen

### Implementering av ER-diagrammet

Jeg har opprettet en MySQL-database med navnet `dyrepensjonat` basert på ER-diagrammet i eksamensoppgaven.

| Tabell   | Beskrivelse                                         |
|----------|-----------------------------------------------------|
| `owners` | Informasjon om eiere og kontaktopplysninger.        |
| `pets`   | Informasjon om kjæledyr og deres eiere.             |
| `rooms`  | Informasjon om romnummer, romtype og pris per døgn. |
| `stays`  | Informasjon om opphold, kjæledyr, rom og datoer.    |

### Primærnøkler og relasjoner

Alle tabellene har en primærnøkkel (`PRIMARY KEY`). Jeg har lagt til `AUTO_INCREMENT` for automatisk generering av
ID-er.

Relasjonene er implementert med fremmednøkler (`FOREIGN KEY`):

- `pets.owner_id` refererer til `owners.owner_id`.
- `stays.pet_id` refererer til `pets.pet_id`.
- `stays.room_id` refererer til `rooms.room_id`.

Alle tre relasjonene er én-til-mange-relasjoner (1:N). Fremmednøklene sikrer at refererte eiere, kjæledyr og rom finnes
i databasen.

### Datatyper og begrensninger

Datatypene følger ER-diagrammet:

- `INT` for primærnøkler og fremmednøkler.
- `VARCHAR` for tekstverdier og kontaktopplysninger.
- `DATE` for ankomst- og avreisedato.
- `DECIMAL(8,2)` for pris per døgn.

Telefonnummer lagres som `VARCHAR` fordi det kan inneholde landskode og innledende nuller.

Alle kolonnene har `NOT NULL` i samsvar med ER-diagrammet. I tillegg til `AUTO_INCREMENT` har jeg lagt til `UNIQUE` på
`room_number` for å sikre at hvert rom har et unikt romnummer. Tabellstrukturen og relasjonene følger ellers
ER-diagrammet.

### Eksempeldata

SQL-scriptet inneholder følgende eksempeldata:

| Tabell     | Antall rader |
|------------|-------------:|
| `owners`   |            8 |
| `pets`     |           12 |
| `rooms`    |            8 |
| `stays`    |           15 |
| **Totalt** |       **43** |

Eksempeldataene viser at en eier kan ha flere kjæledyr, at et kjæledyr kan ha flere opphold, og at et rom kan brukes i
ulike perioder. Eksempeloppholdene overlapper ikke for samme rom. Databasen har foreløpig ingen egen kontroll av
overlappende opphold eller ugyldig rekkefølge på datoene.

### Kjøring av SQL-scriptet

Åpne `database.sql` i DataGrip eller en annen MySQL-klient, koble til MySQL-serveren og kjør hele scriptet.

Scriptet oppretter databasen, tabellene og eksempeldataene. Tabellene opprettes i riktig rekkefølge med hensyn til
fremmednøklene. Ved hjelp av `DROP DATABASE IF EXISTS` slettes den eksisterende databasen før den opprettes på nytt.
Scriptet er dermed laget for å kunne kjøres flere ganger uten manuell opprydding.

**Merk:** Alle eksisterende data i databasen `dyrepensjonat` slettes ved ny kjøring av hele scriptet.

## Oppgave 2 – Flask-applikasjon med CRUD

### Prosjektstruktur

| Fil eller mappe    | Ansvar                                                            |
|--------------------|-------------------------------------------------------------------|
| `app.py`           | Oppstart, routing og HTTP-responser.                              |
| `database.py`      | Klassen `DatabaseConnection`, tilkobling og utføring av SQL.      |
| `models.py`        | Klassen `Stay`, SQL-spørringer og kontroll av romtilgjengelighet. |
| `validation.py`    | Felles validering og uthenting av skjemaverdier.                  |
| `templates/`       | Jinja2-maler for oversikt, registrering og redigering.            |
| `static/`          | Lokal Bootstrap CSS.                                              |
| `requirements.txt` | Python-avhengigheter.                                             |
| `.env.example`     | Eksempel på tilkoblingsinnstillinger.                             |

Jeg har delt opp koden for å skille HTTP-håndtering, databaseoperasjoner, validering og presentasjon. `Stay` mottar et
databaseobjekt og bruker metodene `query()` og `command()`. Hver operasjon åpner og lukker sin egen MySQL-tilkobling.
`query()` returnerer rader som dictionaries, mens `command()` utfører endringer, bekrefter transaksjonen med `commit()`
og returnerer en boolsk verdi. Brukerdata sendes som separate SQL-parametere med `%s`.

### Installasjon og oppstart

Forutsetninger: Python, en kjørende MySQL-server og en MySQL-bruker med nødvendige rettigheter. Jeg har brukt MySQL i
Docker, DataGrip og PyCharm under utviklingen.

1. Åpne prosjektmappen i en terminal. Opprett gjerne et virtuelt miljø:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

2. Installer avhengighetene:

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Kjør hele `database.sql` mot MySQL-serveren. Se advarselen om sletting av eksisterende data under Oppgave 1.
4. Kopier `.env.example` til `.env` og fyll inn egne tilkoblingsinnstillinger:

   ```
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=your_username
   DB_PASSWORD=your_password
   DB_NAME=dyrepensjonat
   ```

5. Start applikasjonen:

   ```bash
   python app.py
   ```

6. Åpne http://127.0.0.1:5000 i nettleseren.

Alternativt kan applikasjonen startes med `python -m flask run`. Endringer i `.env` krever omstart av Flask. Den
virkelige `.env`-filen skal ikke legges i Git eller innleveringsarkivet.

### CRUD og brukergrensesnitt

| Metode    | Rute                          | Funksjon                                                                                     |
|-----------|-------------------------------|----------------------------------------------------------------------------------------------|
| GET       | `/`                           | Viser alle opphold med dyr, art, eier, rom, datoer, døgnpris og totalpris ved hjelp av JOIN. |
| GET, POST | `/stays/add`                  | Viser skjema og registrerer nye opphold.                                                     |
| GET, POST | `/stays/edit/<int:stay_id>`   | Henter og oppdaterer et eksisterende opphold.                                                |
| POST      | `/stays/delete/<int:stay_id>` | Sletter et opphold etter bekreftelse i nettleseren.                                          |

Ved registrering sender nettleseren skjemadata til Flask. Ruten validerer dataene og kaller `Stay.add_stay()`, som
bruker `DatabaseConnection.command()` til å utføre INSERT. Ved vellykket lagring returneres en 303-redirect til
oversikten, som henter oppdaterte data fra databasen.

Jinja2-malene arver felles layout fra `base.html`. Registrering og redigering deler `stay_form.html` for å unngå
duplisering. Datoer vises som DD.MM.YYYY i oversikten, mens datoformatet i HTML-skjemaet følger ISO-formatet. Bootstrap
5.3.3 brukes til styling og er lagt opp til å lastes lokalt. Jinja2-malene er ekskludert fra Prettier fordi automatisk
formatering førte til feil i malene.

### Prisberegning

Oversikten viser både døgnpris og totalpris for hvert opphold.
Døgnprisen vises også i romlisten ved registrering og redigering av opphold.

Totalprisen beregnes direkte i SQL-spørringen i `get_stays()` ved hjelp av funksjonen `DATEDIFF()`.

**Totalpris = antall døgn × døgnpris.**

Avreisedagen regnes ikke med i prisen.
Totalprisen lagres ikke som et eget felt i databasen, men beregnes på nytt når oversikten lastes.
Ved endring av rom eller datoer oppdateres derfor totalprisen automatisk.

### Validering og feilhåndtering

Skjemaene har `required`-felter, men dataene kontrolleres også på serveren. `validate_stay()` kontrollerer at valgte
ID-er finnes, at datoene er gyldige, og at avreisedatoen er etter ankomstdatoen. Ved feil beholdes skjemaverdiene, og
brukeren får en forståelig melding.

Romtilgjengelighet kontrolleres i `is_room_available()`. To perioder overlapper når:

```

check_in < stay["check_out"] and check_out > stay["check_in"]

```

Jeg har lagt til grunn at et rom kan brukes av et nytt dyr på avreisedagen. Ved redigering utelates oppholdet som
redigeres fra sammenligningen. Dersom ingen verdier er endret, går brukeren tilbake til oversikten uten en
UPDATE-spørring.

Ugyldige skjemadata gir HTTP 400. Et opphold som ikke finnes ved redigering, gir HTTP 404. Databasefeil ved innlasting
eller lagring håndteres med generelle feilmeldinger og HTTP 500. Tekniske MySQL-feil skrives til konsollen.

## Testing

Jeg gjennomførte manuelle tester av applikasjonen 30.11.2026 og 01.12.2026.
Totalt ble 31 tester gjennomført med forventet resultat.
De fem siste testene kontrollerte visning av døgnpris og beregning av totalpris.

Ved test av backend-validering ble `required` midlertidig fjernet og deretter lagt tilbake.
Feil ved lagring ble simulert separat fra reelle tilkoblingsfeil.

| Nr. | Test                                           | Forventet resultat                 | Faktisk resultat |
|----:|------------------------------------------------|------------------------------------|------------------|
|   1 | Oppstart av Flask                              | Serveren starter uten debug.       | Som forventet.   |
|   2 | READ                                           | Opphold vises med relaterte data.  | Som forventet.   |
|   3 | CREATE                                         | Gyldig opphold lagres og vises.    | Som forventet.   |
|   4 | UPDATE                                         | Endrede datoer vises i oversikten. | Som forventet.   |
|   5 | Redigering uten endringer                      | Tilbake til oversikten.            | Som forventet.   |
|   6 | Avbryt sletting                                | Oppholdet beholdes.                | Som forventet.   |
|   7 | Bekreft sletting                               | Oppholdet fjernes.                 | Som forventet.   |
|   8 | Overlapp innenfor eksisterende periode         | Avvises.                           | Som forventet.   |
|   9 | Overlapp ved starten av perioden               | Avvises.                           | Som forventet.   |
|  10 | Overlapp ved slutten av perioden               | Avvises.                           | Som forventet.   |
|  11 | Ny periode omslutter eksisterende periode      | Avvises.                           | Som forventet.   |
|  12 | Identiske perioder i samme rom                 | Avvises.                           | Som forventet.   |
|  13 | Avreise på neste ankomstdag                    | Tillates.                          | Som forventet.   |
|  14 | Ankomst på forrige avreisedag                  | Tillates.                          | Som forventet.   |
|  15 | MySQL stoppes i Docker                         | Forståelig feilmelding.            | Som forventet.   |
|  16 | Feil databasenavn i `.env`                     | Tilkobling feiler etter omstart.   | Som forventet.   |
|  17 | Simulert mislykket lagring                     | Feilmelding i skjemaet.            | Som forventet.   |
|  18 | Alle felt tomme                                | Valideringsfeil.                   | Som forventet.   |
|  19 | Kjæledyr ikke valgt                            | Valideringsfeil.                   | Som forventet.   |
|  20 | Rom ikke valgt                                 | Valideringsfeil.                   | Som forventet.   |
|  21 | Ankomstdato mangler                            | Valideringsfeil.                   | Som forventet.   |
|  22 | Avreisedato mangler                            | Valideringsfeil.                   | Som forventet.   |
|  23 | Avreise før ankomst                            | Avvises.                           | Som forventet.   |
|  24 | Like ankomst- og avreisedatoer                 | Avvises.                           | Som forventet.   |
|  25 | Samme periode i ulike rom for ulike dyr        | Tillates.                          | Som forventet.   |
|  26 | Redigering av ukjent ID                        | Feilmelding om manglende opphold.  | Som forventet.   |
|  27 | Døgnpris i registrerings- og redigeringsskjema | 450.00 / 550.00 NOK                | Som forventet.   |
|  28 | Opphold på ett døgn                            | 450.00 NOK                         | 450.00 NOK       |
|  29 | Opphold på fem døgn                            | 2250.00 NOK                        | 2250.00 NOK      |
|  30 | Endring fra fem til sju døgn                   | 3150.00 NOK                        | 3150.00 NOK      |
|  31 | Endring til rom med høyere døgnpris            | 3850.00 NOK                        | 3850.00 NOK      |

Testene 18–26 ble bekreftet samlet. HTTP-statuskoder er ikke dokumentert med separate målinger.

## Kjente begrensninger og videreutvikling

- SQL-scriptet sletter eksisterende data ved ny kjøring. Det er beregnet på oppsett av eksempeldata, ikke produksjon.
- Tilgjengelighetskontrollen og lagringen skjer i separate databaseoperasjoner. Samtidige forespørsler kan derfor føre
  til overlappende bestillinger. I produksjon ville jeg brukt en transaksjonsbasert løsning med egnet låsing.
- Systemet kontrollerer ikke om romtypen passer dyrearten, eller om samme dyr har samtidige opphold i forskjellige rom.
- Feil under kontroll av romtilgjengelighet og et opptatt rom gir samme negative resultat. Sletting av en ukjent ID gir
  HTTP 500 i stedet for 404.
- Applikasjonen har ikke innlogging, tilgangsstyring eller CSRF-beskyttelse. Dette bør innføres før offentlig bruk.
- Flask sin innebygde utviklingsserver bør erstattes av en produksjonsserver. Jeg ville også lagt til automatiserte
  tester og bedre logging.
- Totalprisen beregnes ut fra rommets gjeldende døgnpris. I en produksjonsløsning ville jeg lagret prisen på
  bestillingstidspunktet for å bevare historiske priser.

## Refleksjon over bruk av KI

Jeg brukte ChatGPT som støtte under planlegging, utvikling, feilsøking, testing og dokumentasjon. KI hjalp meg med å
forstå kravene, foreslo eksempeldata og ga forklaringer på blant annet fremmednøkler, parameteriserte SQL-spørringer,
miljøvariabler og HTTP-metoder.

Jeg opprettet databasen og tabellene selv. Under utviklingen fikk jeg forslag til kode og struktur, blant annet for
databaseklassen, CRUD-rutene, felles validering og Jinja2-malene. KI hjalp meg også med å forbedre JOIN-spørringen og
kontrollen av overlappende opphold, slik at ulike typer datooverlapp håndteres og et opphold ikke sammenlignes med seg
selv ved redigering.

Jeg vurderte forslagene underveis og valgte blant annet å bruke én modellklasse for opphold i stedet for separate
klasser for dyr og rom. Jeg valgte også `.env` for tilkoblingsinnstillinger og Bootstrap for brukergrensesnittet. Jeg
brukte en vanlig løkke for å kontrollere endringer ved redigering, fremfor en løsning med `all()` som jeg ikke hadde
lært. Jeg beholdt omdirigering uten ekstra melding når et opphold redigeres uten endringer.

Jeg utvidet også applikasjonen på eget initiativ med visning av døgnpris og beregning av totalpris for opphold.
Jeg implementerte beregningen ved hjelp av SQL-funksjonen DATEDIFF () og brukte deretter KI til å gjennomgå løsningen.

KI-forslagene måtte kontrolleres. Under refaktoreringen av valideringen ble håndteringen av skjemaverdier først utelatt
i et forslag. Jeg oppdaget dette og tok det opp slik at løsningen kunne korrigeres. KI misforstod også først problemet
med formatering av Jinja2-malene. Etter videre feilsøking identifiserte vi Prettier som årsak, og jeg ekskluderte malene
fra automatisk formatering.

Jeg gjennomførte de manuelle funksjons- og valideringstestene selv. KI bidro med forslag til testtilfeller og forventede
resultater, men resultatene bygger på mine egne observasjoner. KI har gjort det lettere å forstå sammenhengen mellom
nettleser, Flask og MySQL, samtidig som jeg har måttet vurdere, tilpasse og kontrollere forslagene. Jeg er ansvarlig for
den endelige løsningen og for å kunne forklare koden og valgene jeg har gjort.

## Oppgave 3 – Videopresentasjon

Videopresentasjonen leveres som en egen videofil
sammen med eksamensbesvarelsen.
