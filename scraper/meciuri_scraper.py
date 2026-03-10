import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import os
import time

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

def parseaza_etapa(html, etapa, editie):
    soup = BeautifulSoup(html, 'html.parser')
    randuri = soup.find_all('tr')
    meciuri = []

    # Extragem ID-urile meciurilor (fara duplicate)
    id_uri = []
    for link in soup.find_all('a', href=True):
        href = link['href']
        if 'statistici/' in href:
            id_meci = href.split('statistici/')[1]
            if id_meci not in id_uri:
                id_uri.append(id_meci)

    for i, rand in enumerate(randuri):
        celule = rand.find_all('td')
        if len(celule) != 3:
            continue
        data_text = celule[0].get_text(strip=True)
        if not data_text or 'Data' in data_text or ',' not in data_text:
            continue

        try:
            td_rezultat = celule[1]
            echipa_acasa_div = td_rezultat.find('div', class_='echipa-etapa-1')
            echipa_acasa = echipa_acasa_div.find('div', class_='hiddenMobile').get_text(strip=True)
            echipa_deplasare_div = td_rezultat.find('div', class_='echipa-etapa-2')
            echipa_deplasare = echipa_deplasare_div.find('div', class_='hiddenMobile').get_text(strip=True)
            scoruri = td_rezultat.find_all('div', class_='scor-goluri')
            if len(scoruri) >= 2:
                scor_acasa = scoruri[0].get_text(strip=True)
                scor_deplasare = scoruri[1].get_text(strip=True)
            else:
                scor_acasa = '-'
                scor_deplasare = '-'

            # Asociem ID-ul meciului
            id_meci = id_uri[len(meciuri)] if len(meciuri) < len(id_uri) else None

            meci = {
                "editie": editie,
                "etapa": etapa,
                "data": data_text,
                "echipa_acasa": echipa_acasa,
                "echipa_deplasare": echipa_deplasare,
                "scor_acasa": scor_acasa,
                "scor_deplasare": scor_deplasare,
                "id_meci": id_meci,
            }
            meciuri.append(meci)

        except (AttributeError, IndexError):
            continue

    return meciuri

def scrapeaza_toate_etapele(editie=55, total_etape=30):
    toate_meciurile = []

    for etapa in range(1, total_etape + 1):
        url = f"https://lpf.ro/ajax/rezultate-etapa.php?editie={editie}&etapa={etapa}"
        print(f"Scraping etapa {etapa}/{total_etape}...", end=" ")

        response = requests.get(url, headers=headers)

        if response.status_code != 200:
            print(f"Eroare status {response.status_code}")
            continue

        meciuri = parseaza_etapa(response.text, etapa, editie)
        toate_meciurile.extend(meciuri)
        print(f"{len(meciuri)} meciuri")

        # Pauza intre requesturi ca sa nu supraincarcam serverul
        time.sleep(0.5)

    return toate_meciurile

if __name__ == "__main__":
    print("Se scrapeaza rezultatele Liga 1...\n")
    meciuri = scrapeaza_toate_etapele(editie=55, total_etape=30)

    if not meciuri:
        print("Nu s-au găsit meciuri!")
    else:
        df = pd.DataFrame(meciuri)
        print(f"\nTotal meciuri extrase: {len(df)}")
        print(df.head(10).to_string())

        os.makedirs("scraper/raw_data", exist_ok=True)
        fisier = "scraper/raw_data/meciuri_sezon_55.csv"
        df.to_csv(fisier, index=False, encoding='utf-8-sig')
        print(f"\nSalvat în {fisier}")