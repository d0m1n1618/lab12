# Laboratorium 12 – Business Intelligence w Metabase

Projekt wykonany w ramach laboratorium z przedmiotu **Nowoczesne Technologie Przetwarzania Danych**.

**Temat:** Business Intelligence – wizualizacja i analiza danych w narzędziu Metabase.

## 1. Cel laboratorium

Celem ćwiczenia było praktyczne przejście przez cały proces Business Intelligence:

- przygotowanie środowiska PostgreSQL i Metabase w Dockerze,
- przygotowanie danych transakcyjnych,
- załadowanie danych do bazy analitycznej,
- podłączenie Metabase do PostgreSQL,
- utworzenie pytań analitycznych i wizualizacji,
- zdefiniowanie wskaźników KPI,
- przygotowanie interaktywnego dashboardu,
- analiza wyników i sformułowanie wniosków biznesowych.

## 2. Wykorzystane technologie

W projekcie wykorzystano:

- Docker Desktop i Docker Compose,
- PostgreSQL 16,
- Metabase,
- Python 3.11,
- pandas,
- SQLAlchemy,
- psycopg2,
- pliki CSV.

W pliku `docker-compose.yml` wykorzystano obrazy:

```text
postgres:16
metabase/metabase:latest
```

PostgreSQL został wystawiony lokalnie na porcie `5433`, ponieważ port `5432` był już zajęty w systemie Windows. Wewnątrz sieci Docker baza nadal działa na standardowym porcie `5432`.

Metabase łączy się z bazą za pomocą parametrów:

```text
Host: postgres
Port: 5432
Database: ntpd
Username: bi
Password: bi
```

Skrypty uruchamiane lokalnie w Windows łączą się przez:

```text
127.0.0.1:5433
```

## 3. Uruchomienie środowiska

Środowisko uruchomiono poleceniem:

```cmd
docker compose up -d
```

Stan kontenerów można sprawdzić poleceniem:

```cmd
docker compose ps
```

Metabase jest dostępny pod adresem:

```text
http://localhost:3000
```

Zatrzymanie środowiska:

```cmd
docker compose down
```

## 4. Przygotowanie danych

Dane wejściowe zostały wygenerowane skryptem:

```cmd
python src\generate_transactions.py
```

Generator utworzył plik:

```text
data/transactions.csv
```

Zbiór zawiera **1500 transakcji** oraz następujące kolumny:

- `transaction_id` – identyfikator transakcji,
- `event_time` – czas transakcji,
- `user_id` – identyfikator użytkownika,
- `category` – kategoria produktu,
- `amount` – wartość transakcji,
- `status` – status transakcji.

Kategorie występujące w danych:

```text
books
clothing
electronics
home
sports
```

Statusy transakcji:

```text
paid
pending
cancelled
```

### Potwierdzenie wygenerowania danych

![Generowanie danych](screenshots/01_data_generation.png)

## 5. Załadowanie danych do PostgreSQL

Dane załadowano do tabeli `transactions` za pomocą skryptu:

```cmd
python src\load_to_postgres.py
```

Połączenie zostało utworzone za pomocą SQLAlchemy:

```python
engine = create_engine(
    "postgresql+psycopg2://bi:bi@127.0.0.1:5433/ntpd"
)
```

Dane zapisano do tabeli poleceniem:

```python
df.to_sql(
    "transactions",
    engine,
    if_exists="replace",
    index=False
)
```

Poprawność załadowania danych została sprawdzona skryptem:

```cmd
python src\check_postgres_data.py
```

Uzyskano:

```text
Liczba rekordów: 1500
Przychód z transakcji paid: 353198.30
```

## 6. Połączenie Metabase z bazą danych

W Metabase dodano połączenie do bazy PostgreSQL. Po synchronizacji widoczna była tabela `transactions` zawierająca 1500 rekordów.

### Widok ogólny tabeli

![Widok ogólny tabeli](screenshots/02_metabase_overview.png)

### Podgląd opłaconych transakcji

Pierwsze pytanie zostało utworzone w wizualnym kreatorze Metabase bez pisania SQL. Zastosowano filtr:

```text
status = paid
```

Wynik przedstawiono jako tabelę, ponieważ taki format najlepiej nadaje się do przeglądania pojedynczych rekordów i kontroli poprawności danych.

![Tabela opłaconych transakcji](screenshots/03_paid_transactions_table.png)

## 7. Pytania analityczne i wizualizacje

### 7.1. Przychód i liczba transakcji według kategorii

Przygotowano agregację według kategorii, obejmującą:

- liczbę opłaconych transakcji,
- sumę wartości `amount`.

Wynik przedstawiono na wykresie słupkowym.

Wykres słupkowy jest właściwym wyborem, ponieważ umożliwia szybkie porównanie wartości między kategoriami.

![Przychód według kategorii](screenshots/04_revenue_by_category.png)

Uzyskane wyniki:

| Kategoria | Liczba opłaconych transakcji | Przychód |
|---|---:|---:|
| electronics | 204 | 136 993,80 |
| sports | 225 | 82 759,59 |
| home | 215 | 67 358,08 |
| clothing | 218 | 38 702,24 |
| books | 222 | 27 384,59 |

Największy przychód wygenerowała kategoria `electronics`.

### 7.2. Dzienny trend sprzedaży – zapytanie SQL

Utworzono pytanie zapisane jako natywne zapytanie SQL:

```sql
SELECT
    DATE(event_time) AS sales_date,
    COUNT(*) AS events_count,
    ROUND(SUM(amount)::numeric, 2) AS revenue
FROM transactions
WHERE status = 'paid'
GROUP BY DATE(event_time)
ORDER BY sales_date;
```

Wynik przedstawiono na wykresie liniowym.

Wykres liniowy jest odpowiedni do prezentacji zmian w czasie, ponieważ pokazuje wzrosty, spadki oraz lokalne maksima sprzedaży w kolejnych dniach.

![Dzienny trend sprzedaży](screenshots/05_daily_sales_trend_sql.png)

## 8. Wskaźniki KPI

### 8.1. KPI 1 – łączny przychód

Pierwszy KPI przedstawia sumę wartości wszystkich opłaconych transakcji:

```text
353 198,30
```

Wskaźnik odpowiada na pytanie, jaka wartość sprzedaży została faktycznie zrealizowana.

![KPI łączny przychód](screenshots/06_kpi_total_revenue.png)

### 8.2. KPI 2 – średnia wartość opłaconej transakcji

Drugi KPI przedstawia średnią wartość transakcji o statusie `paid`:

```text
325,83
```

Wskaźnik pokazuje przeciętną wartość jednej zakończonej sprzedaży.

![KPI średnia transakcja](screenshots/07_kpi_average_transaction.png)

### 8.3. Udział statusów transakcji

Przygotowano również analizę udziału poszczególnych statusów:

| Status | Udział |
|---|---:|
| paid | 72,27% |
| pending | 17,87% |
| cancelled | 9,87% |

Wykres kołowy został wykorzystany, ponieważ dobrze pokazuje udział części w całym zbiorze 1500 transakcji.

![Udział statusów](screenshots/08_transaction_status_share.png)

## 9. Dashboard

Utworzono interaktywny dashboard zawierający pięć kart:

1. KPI – łączny przychód,
2. KPI – średnia wartość transakcji,
3. przychód według kategorii,
4. udział statusów transakcji,
5. dzienny trend sprzedaży.

Najważniejsze wskaźniki zostały umieszczone w górnej części dashboardu, natomiast wykresy szczegółowe poniżej.

### Dashboard bez filtrów

![Dashboard bez filtrów](screenshots/09_dashboard_full.png)

## 10. Filtry i interaktywność

Do dashboardu dodano dwa filtry:

- `Kategoria`,
- `Zakres Dat`.

Filtry zostały połączone ze wszystkimi kartami. Dla pytania SQL zastosowano zmienne typu `Field Filter`:

```sql
[[AND {{category_filter}}]]
[[AND {{date_filter}}]]
```

Zmienne zostały przypisane do pól:

```text
category_filter → Transactions.Category
date_filter → Transactions.Event Time
```

Dzięki temu zmiana filtrów aktualizuje KPI, wykres kategorii, udział statusów oraz trend sprzedaży.

### Przykładowy test interaktywności

Zastosowane filtry:

```text
Kategoria: electronics
Zakres dat: 1 maja 2026 – 15 maja 2026
```

Po zastosowaniu filtrów uzyskano:

```text
Łączny przychód: 58 464,69
Średnia wartość transakcji: 628,65
Liczba wszystkich transakcji w wybranym zakresie: 132
```

Rozkład statusów w wybranym zakresie:

```text
paid: 70,5%
pending: 17,4%
cancelled: 12,1%
```

![Dashboard z filtrami](screenshots/10_dashboard_filtered.png)

Wynik potwierdza, że filtry działają poprawnie i aktualizują wszystkie powiązane karty.

## 11. Analiza biznesowa

### Która kategoria generuje największy przychód?

Największy przychód wygenerowała kategoria `electronics`:

```text
136 993,80
```

Liczba opłaconych transakcji w tej kategorii wyniosła 204. Nie jest to największa liczba transakcji spośród wszystkich kategorii, jednak średnia wartość pojedynczej transakcji jest znacznie wyższa niż w pozostałych grupach.

Oznacza to, że główną przyczyną wysokiego przychodu kategorii `electronics` jest wysoka wartość jednostkowa transakcji, a nie wyłącznie ich liczba.

### Jak zmieniała się sprzedaż w czasie?

Dzienny wykres sprzedaży pokazuje zmienność przychodu i liczby transakcji w kolejnych dniach maja 2026 roku. Widoczne są dni o wyraźnie wyższej sprzedaży oraz okresy spadków.

Najwyższe lokalne maksimum wystąpiło w okolicach 21 maja. Liczba transakcji i wartość przychodu zmieniały się w podobnym kierunku, ale nie zawsze proporcjonalnie. Wynika to z różnic w wartości pojedynczych transakcji.

### Wpływ filtrów

Po ograniczeniu analizy do kategorii `electronics` i pierwszej połowy maja średnia wartość transakcji wzrosła z:

```text
325,83
```

do:

```text
628,65
```

Potwierdza to, że transakcje elektroniczne mają znacznie większą wartość jednostkową niż średnia dla całego zbioru.

## 12. Udostępnianie wyników

Wyniki zostały zapisane w kolekcji Metabase i wykorzystane jako karty interaktywnego dashboardu.

Metabase umożliwia także:

- eksport wyników pytania do CSV, XLSX lub JSON,
- udostępnienie dashboardu przez link,
- utworzenie subskrypcji e-mail,
- zapis wykresu jako obrazu.

W ramach laboratorium sposobem udostępniania wyników było zapisanie pytań i dashboardu we wspólnej kolekcji.

## 13. Odpowiedzi na pytania teoretyczne

### Czym różni się przetwarzanie danych od warstwy Business Intelligence?

Przetwarzanie danych obejmuje ich pobieranie, czyszczenie, transformowanie i zapisanie w odpowiednim formacie lub bazie danych. Jego wynikiem są dane przygotowane do dalszego użycia.

Warstwa Business Intelligence wykorzystuje przygotowane dane do tworzenia analiz, KPI, wykresów i dashboardów wspierających podejmowanie decyzji.

W tym laboratorium Python i PostgreSQL odpowiadały za przygotowanie i przechowywanie danych, natomiast Metabase odpowiadał za ich analizę oraz wizualizację.

### Czym różni się dashboard od raportu statycznego?

Dashboard jest interaktywny. Użytkownik może zmieniać filtry, zakres dat i analizowaną kategorię, a wyniki są aktualizowane automatycznie.

Raport statyczny przedstawia wyniki w ustalonej postaci, np. jako dokument PDF. Jest łatwy do archiwizacji, ale nie pozwala na samodzielną eksplorację danych.

### Czym różni się zapytanie ad-hoc od zdefiniowanego wskaźnika KPI?

Zapytanie ad-hoc jest tworzone w celu uzyskania jednorazowej odpowiedzi na konkretne pytanie, np. sprawdzenia sprzedaży w wybranym dniu.

KPI jest zdefiniowaną i powtarzalną miarą biznesową, która może być regularnie monitorowana i porównywana w czasie. Przykładami KPI z laboratorium są łączny przychód i średnia wartość transakcji.

## 14. Porównanie narzędzi BI

### Metabase

Zalety:

- prosty interfejs,
- szybka konfiguracja,
- wizualny kreator zapytań,
- możliwość używania SQL,
- łatwe tworzenie dashboardów.

Metabase dobrze sprawdza się w małych i średnich projektach, zespołach analitycznych oraz szybkich wdrożeniach BI.

### Power BI

Power BI oferuje bardziej rozbudowane modelowanie danych, język DAX i integrację z ekosystemem Microsoft. Jest wygodniejszy w organizacjach korzystających z Microsoft 365, Azure i Excela.

### Apache Superset

Superset jest otwartym narzędziem BI przeznaczonym głównie dla bardziej technicznych użytkowników. Oferuje rozbudowane możliwości wizualizacji i pracy z dużą liczbą źródeł danych, ale jego konfiguracja jest bardziej złożona.

### Grafana

Grafana najlepiej sprawdza się w monitoringu systemów, infrastruktury, aplikacji oraz danych czasowych. Jest szczególnie przydatna w dashboardach operacyjnych i obserwowalności.

## 15. Wnioski

1. Metabase umożliwia szybkie przejście od danych zapisanych w bazie do interaktywnych analiz biznesowych.
2. PostgreSQL dobrze sprawdził się jako prosta baza analityczna dla danych transakcyjnych.
3. Wykresy i KPI pozwoliły łatwo zidentyfikować najważniejsze informacje bez analizowania surowych rekordów.
4. Największy przychód wygenerowała kategoria `electronics`, mimo że liczba transakcji była zbliżona do pozostałych kategorii.
5. Filtry kategorii i zakresu dat umożliwiły interaktywną analizę wybranego fragmentu danych.
6. Wykres liniowy pokazał zmienność sprzedaży w czasie i ułatwił identyfikację okresów zwiększonej aktywności.
7. Dashboard jest bardziej użyteczny operacyjnie niż raport statyczny, ponieważ umożliwia użytkownikowi samodzielne filtrowanie i eksplorację danych.
8. Laboratorium zrealizowało pełny proces BI: od wygenerowania danych, przez zapis w bazie, aż do wizualizacji, KPI i analizy biznesowej.

## 16. Podsumowanie realizacji zadań

- Zadanie 1 – przygotowano środowisko Docker z PostgreSQL i Metabase.
- Zadanie 2 – wygenerowano i załadowano 1500 rekordów do tabeli `transactions`.
- Zadanie 3 – utworzono pytania wizualne, agregacje oraz zapytanie SQL i dobrano odpowiednie wykresy.
- Zadanie 4 – zbudowano dashboard z co najmniej czterema kartami oraz filtrami kategorii i zakresu dat.
- Zadanie 5 – zdefiniowano KPI, przeprowadzono analizę biznesową, opisano sposób udostępniania oraz porównano Metabase z innymi narzędziami BI.

Wszystkie wymagania laboratorium zostały zrealizowane.
