import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import os

url = "https://lpf.ro/liga-1"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

def get_nume_echipa(celula):
    # Luam doar primul span ca sa evitam dublarea
    span = celula.find('span')
    if span:
        return span.get_text(strip=True)
    return celula.get_text(strip=True)

def parseaza_tabel(tabel, tip):
    randuri = tabel.find_all('tr')
    echipe = []

    for rand in randuri:
        celule = rand.find_all('td')

        if len(celule) != 13:
            continue

        pozitie_text = celule[1].get_text(strip=True)
        if not pozitie_text.isdigit():
            continue

        try:
            echipa = {
                "tip_clasament": tip,
                "pozitie": int(pozitie_text),
                "echipa": get_nume_echipa(celule[3]),
                "mj": int(celule[4].get_text(strip=True) or 0),
                "v": int(celule[5].get_text(strip=True) or 0),
                "e": int(celule[6].get_text(strip=True) or 0),
                "i": int(celule[7].get_text(strip=True) or 0),
                "gm": int(celule[8].get_text(strip=True) or 0),
                "gp": int(celule[9].get_text(strip=True) or 0),
                "forma": celule[10].get_text(strip=True),
                "golaveraj": celule[11].get_text(strip=True),
                "puncte": int(celule[12].get_text(strip=True) or 0),
            }
            echipe.append(echipa)
        except (IndexError, ValueError) as e:
            print(f"Eroare la randul {pozitie_text}: {e}")
            continue

    return echipe

def scrapeaza_clasament():
    print("Se accesează lpf.ro...")
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print(f"Eroare: status code {response.status_code}")
        return

    soup = BeautifulSoup(response.text, 'html.parser')
    tabele = soup.find_all('table', class_='clasament_general')

    date = []
    date += parseaza_tabel(tabele[5], "sezon_regular")
    date += parseaza_tabel(tabele[2], "playoff")
    date += parseaza_tabel(tabele[8], "playout")

    if not date:
        print("Nu s-au găsit date!")
        return

    df = pd.DataFrame(date)
    print(f"Date extrase: {len(df)} înregistrări\n")
    print(df.to_string())

    os.makedirs("scraper/raw_data", exist_ok=True)
    data_azi = datetime.now().strftime("%Y-%m-%d")
    fisier = f"scraper/raw_data/clasament_{data_azi}.csv"
    df.to_csv(fisier, index=False, encoding='utf-8-sig')
    print(f"\n Salvat în {fisier}")

if __name__ == "__main__":
    scrapeaza_clasament()