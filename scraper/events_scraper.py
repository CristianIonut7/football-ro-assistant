import requests
from bs4 import BeautifulSoup
import pandas as pd
import os
import time

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

def get_tip_eveniment(div):
    img = div.find('img')
    if not img:
        return None
    src = img.get('src', '')
    if 'gol.png' in src:
        return 'gol'
    elif 'cartonas_galben.png' in src:
        return 'cartonas_galben'
    elif 'cartonas_rosu.png' in src:
        return 'cartonas_rosu'
    elif 'schimbare.png' in src:
        return 'schimbare'
    return None

def parseaza_evenimente(soup, id_meci):
    tab = soup.find('div', id='tab_evenimente')
    if not tab:
        return []

    evenimente = []
    for div in tab.find_all('div', class_=['event_gazda', 'event_oaspeti']):
        echipa = 'gazda' if 'event_gazda' in div.get('class', []) else 'oaspeti'
        tip = get_tip_eveniment(div)
        if not tip:
            continue

        minut_div = div.find('div', class_='minut')
        minut = minut_div.get_text(strip=True).replace("'", "") if minut_div else None

        if tip == 'schimbare':
            jucator_out = div.find('span', class_='jucator-out')
            jucator_in = div.find('span', class_='jucator-in')
            eveniment = {
                "id_meci": id_meci,
                "tip": tip,
                "echipa": echipa,
                "minut": minut,
                "jucator": jucator_out.get_text(strip=True) if jucator_out else None,
                "jucator_in": jucator_in.get_text(strip=True) if jucator_in else None,
            }
        else:
            texte = [t.strip() for t in div.find_all(string=True, recursive=False) if t.strip()]
            jucator = texte[0] if texte else None
            eveniment = {
                "id_meci": id_meci,
                "tip": tip,
                "echipa": echipa,
                "minut": minut,
                "jucator": jucator,
                "jucator_in": None,
            }

        evenimente.append(eveniment)

    return evenimente

def parseaza_avancronica(soup, id_meci):
    tab = soup.find('div', id='tab_avancronica')
    if not tab:
        return None
    text = tab.get_text(separator='\n', strip=True)
    if not text or len(text) < 50:
        return None
    return {"id_meci": id_meci, "text": text}

def scrapeaza_toate_meciurile():
    # Citim CSV-ul cu meciurile
    df_meciuri = pd.read_csv('scraper/raw_data/meciuri_sezon_55.csv')
    id_uri = df_meciuri['id_meci'].dropna().astype(int).tolist()

    print(f"Total meciuri de scrapat: {len(id_uri)}\n")

    toate_evenimentele = []
    toate_avancronicile = []
    erori = []

    for i, id_meci in enumerate(id_uri):
        print(f"[{i+1}/{len(id_uri)}] Scraping meci {id_meci}...", end=" ")

        try:
            url = f"https://lpf.ro/statistici/{id_meci}"
            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code != 200:
                print(f"Status {response.status_code}")
                erori.append(id_meci)
                continue

            soup = BeautifulSoup(response.text, 'html.parser')

            evenimente = parseaza_evenimente(soup, id_meci)
            avancronica = parseaza_avancronica(soup, id_meci)

            toate_evenimentele.extend(evenimente)
            if avancronica:
                toate_avancronicile.append(avancronica)

            print(f"{len(evenimente)} evenimente, avancronica: {'da' if avancronica else 'nu'}")

        except Exception as e:
            print(f"Eroare: {e}")
            erori.append(id_meci)

        time.sleep(0.5)

    # Salvam evenimentele
    os.makedirs("scraper/raw_data", exist_ok=True)

    if toate_evenimentele:
        df_ev = pd.DataFrame(toate_evenimentele)
        df_ev.to_csv('scraper/raw_data/evenimente_sezon_55.csv', index=False, encoding='utf-8-sig')
        print(f"\nEvenimente salvate: {len(df_ev)} înregistrări")

    if toate_avancronicile:
        df_av = pd.DataFrame(toate_avancronicile)
        df_av.to_csv('scraper/raw_data/avancronici_sezon_55.csv', index=False, encoding='utf-8-sig')
        print(f"Avancronici salvate: {len(df_av)} înregistrări")

    if erori:
        print(f"\nErori la {len(erori)} meciuri: {erori}")

    print("\nGata!")

if __name__ == "__main__":
    scrapeaza_toate_meciurile()