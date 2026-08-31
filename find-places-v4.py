import argparse
import csv
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime
from difflib import SequenceMatcher

TARGET_SEARCH_NAME = "Platz der Deutschen Einheit"

def calculate_similarity(str1: str, str2: str) -> float:
    """
    Berechnet die Textähnlichkeit zwischen zwei Strings als Wert zwischen 0.0 und 1.0.
    1.0 bedeutet eine 100%ige Übereinstimmung.
    """
    return round(SequenceMatcher(None, str1.lower(), str2.lower()).ratio(), 4)

def search_places(city_name: str, api_key: str) -> tuple[list[str], float]:
    """
    Sucht via Google Places Text Search API nach 'Platz der Deutschen Einheit' 
    in der angegebenen Stadt.
    
    Rückgabe:
    - Liste formatierter Ergebnisse mit Score-Präfix für einfache Sortierung
    - Höchster Ähnlichkeitswert (Best Match Score) für diese Stadt
    """
    query = f"{TARGET_SEARCH_NAME} in {city_name}"
    base_url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
    
    params = urllib.parse.urlencode({
        "query": query,
        "key": api_key,
        "language": "de"
    })
    full_url = f"{base_url}?{params}"
    formatted_results = []
    best_score = 0.0
    
    try:
        req = urllib.request.Request(full_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
            
            status = data.get("status")
            if status == "OK":
                for place in data.get("results", []):
                    address = place.get("formatted_address", "")
                    place_id = place.get("place_id")
                    place_name = place.get("name", TARGET_SEARCH_NAME)
                    
                    # Validierung: Prüfen, ob der Stadtname in der Adresse vorkommt
                    base_city = city_name.split()[0].replace(",", "")
                    if base_city.lower() in address.lower() and place_id:
                        link = f"https://www.google.com/maps/place/?q=place_id:{place_id}"
                        
                        # Ähnlichkeit berechnen
                        score = calculate_similarity(TARGET_SEARCH_NAME, place_name)
                        if score > best_score:
                            best_score = score
                        
                        # Fester Präfix für alphanumerische Sortierbarkeit (4 Nachkommastellen)
                        formatted_score = f"{score:.4f}"
                        formatted_entry = f'[Score: {formatted_score}] "{place_name}" [{link}]'
                        formatted_results.append(formatted_entry)
                        
            elif status != "ZERO_RESULTS":
                print(f"Hinweis: API-Status '{status}' für Stadt '{city_name}'", file=sys.stderr)
                
    except Exception as e:
        print(f"Fehler bei API-Anfrage für '{city_name}': {e}", file=sys.stderr)
        
    return formatted_results, best_score

def generate_output_filename(input_path: str) -> str:
    """
    Erzeugt den Ausgabenamen gemäß ISO 8601 Datumsformat (YYYYMMDD_HHMMSS).
    """
    base, ext = os.path.splitext(input_path)
    now_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{base}_{now_str}{ext}"

def main():
    parser = argparse.ArgumentParser(
        description="Sucht 'Platz der Deutschen Einheit' in Städten aus einer CSV-Datei via Google Maps API."
    )
    parser.add_argument("csv_file", help="Pfad zur Eingabe-CSV-Datei")
    parser.add_argument(
        "--api-key", 
        help="Google Maps API-Schlüssel (alternativ über Umgebungsvariable GOOGLE_MAPS_API_KEY setzen)",
        default=os.environ.get("GOOGLE_MAPS_API_KEY")
    )
    
    args = parser.parse_args()
    
    if not args.api_key:
        print("Fehler: Kein Google Maps API-Schlüssel angegeben!", file=sys.stderr)
        sys.exit(1)
        
    if not os.path.exists(args.csv_file):
        print(f"Fehler: Datei '{args.csv_file}' wurde nicht gefunden.", file=sys.stderr)
        sys.exit(1)
        
    output_path = generate_output_filename(args.csv_file)
    rows_to_write = []
    max_links = 0
    
    # 1. Einlesen der Eingabe-CSV
    with open(args.csv_file, mode="r", encoding="utf-8") as infile:
        reader = csv.reader(infile)
        header = next(reader, None)
        
        if not header:
            print("Fehler: Die CSV-Datei ist leer.", file=sys.stderr)
            sys.exit(1)
            
        for row in reader:
            if not row or len(row) < 2:
                continue
            
            city = row[0].strip()
            population = row[1].strip()
            
            print(f"Verarbeite: {city}...")
            links, best_score = search_places(city, args.api_key)
            
            if len(links) > max_links:
                max_links = len(links)
                
            rows_to_write.append((city, population, best_score, links))
            
    # 2. Schreiben der Ergebnisse in die Ausgabe-CSV
    with open(output_path, mode="w", encoding="utf-8", newline="") as outfile:
        writer = csv.writer(outfile)
        
        # Header inklusive Match_Score und Link-Spalten
        out_header = ["Stadt", "Einwohner", "Match_Score"]
        for i in range(1, max_links + 1):
            out_header.append(f"Ort_Link_{i}")
            
        writer.writerow(out_header)
        
        for city, population, best_score, links in rows_to_write:
            row = [city, population, f"{best_score:.4f}"] + links
            writer.writerow(row)
            
    print(f"Verarbeitung abgeschlossen! Ausgabe gespeichert unter: {output_path}")

if __name__ == "__main__":
    main()