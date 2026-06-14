# PeopleDetection MVP

Prosty prototyp: wykrywa osoby, pozwala narysowac strefe, pokazuje timer obecnosci i wyzwala alerty.

## Funkcje

- Webcam, RTSP lub plik video (`--source`)
- Detekcja osob przez YOLO (`ultralytics`, domyslnie `yolov8n.pt`)
- Strefa rysowana myszka (zapisywana do `config/zone.json`)
- Alert wejscia do strefy (`enter_zone`)
- Alert przekroczenia progu czasu (`zone_threshold`, domyslnie 10s)
- Podglad UI: boxy osob, strefa, timer sekund

## Wymagania

- Python 3.10+
- Kamera lokalna lub URL RTSP / plik

## Instalacja

```powershell
cd C:\Users\chubo\PycharmProjects\PeopleDetection
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Uruchomienie

### Webcam (domyslnie kamera 0)

```powershell
cd C:\Users\chubo\PycharmProjects\PeopleDetection
python -m app.main --source 0 --threshold-seconds 10
```

### RTSP

```powershell
cd C:\Users\chubo\PycharmProjects\PeopleDetection
python -m app.main --source "rtsp://user:pass@ip:554/stream1" --threshold-seconds 10
```

### Plik video

```powershell
cd C:\Users\chubo\PycharmProjects\PeopleDetection
python -m app.main --source "sample.mp4" --threshold-seconds 10
```

## Sterowanie UI

- `LPM + przeciagniecie` (w trybie rysowania): rysowanie strefy
- `r`: wlacz ponowne rysowanie strefy
- `c`: wyczysc strefe i narysuj od nowa
- `q`: wyjscie

Po narysowaniu strefa zostanie zapisana do `config/zone.json`.

## Opcjonalny webhook

Mozesz wysylac alerty POST JSON:

```powershell
python -m app.main --source 0 --webhook "http://localhost:8000/alert"
```

Payload przykladowy:

```json
{
  "type": "zone_threshold",
  "message": "Osoba w strefie >= 10.0s.",
  "timestamp": "2026-03-31T10:00:00.000000Z",
  "seconds_in_zone": 10.2
}
```

## Szybki test logiki (bez kamery)

```powershell
cd C:\Users\chubo\PycharmProjects\PeopleDetection
python -m unittest discover -s tests -v
```

## Uwagi (MVP)

- Timer jest dla sytuacji "co najmniej jedna osoba jest w strefie" (bez sledzenia ID osoby).
- Dla produkcji warto dodac tracking obiektow (np. ByteTrack) i odporniejszy mechanizm alertow.

