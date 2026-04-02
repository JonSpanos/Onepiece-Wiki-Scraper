import requests
from bs4 import BeautifulSoup
import csv
import time
import re

API_URL = "https://onepiece.fandom.com/api.php"

# To determine the arc by chapter count
def determineArc(chapter):
    if (0 <= chapter and chapter <= 7):
        return "ROMANCEDAWN"
    elif (8 <= chapter and chapter <= 21):
        return "ORANGETOWN"
    elif (22 <= chapter <= 41):
        return "SYRUPVILLAGE"
    elif (42 <= chapter <= 68):
        return "BARATIE"
    elif (69 <= chapter <= 95):
        return "ARLONGPARK"
    elif (96 <= chapter <= 100):
        return "LOGUETOWN"
    elif (101 <= chapter <= 105):
        return "REVERSEMOUNTAIN"
    elif (106 <= chapter <= 114):
        return "WHISKYPEAK"
    elif (115 <= chapter <= 129):
        return "LITTLEGARDEN"
    elif (130 <= chapter <=154):
        return "DRUMISLAND"
    elif (155 <= chapter <= 217):
        return "ALABASTA"
    elif (218 <= chapter <= 236):
        return "JAYA"
    elif (237 <= chapter <= 302):
        return "SKYPIEA"
    elif (303 <= chapter <= 321):
        return "LONGRING"
    elif (322 <= chapter <= 374):
        return "WATER7"
    elif (375 <= chapter <= 430):
        return "ENIESLOBBY"
    elif (431 <= chapter <= 441):
        return "POSTENIESLOBBY"
    elif (442 <= chapter <= 489):
        return "THRILLERBARK"
    elif (490 <= chapter <= 513):
        return "SABAODY"
    elif (514 <= chapter <= 524):
        return "AMAZONLILY"
    elif (525 <= chapter <= 549):
        return "IMPELDOWN"
    elif (550 <= chapter <= 580):
        return "MARINEFORD"
    elif (581 <= chapter <= 597):
        return "POSTWAR"
    elif (598 <= chapter <= 602):
        return "RETURNTOSABAODY"
    elif (603 <= chapter <= 653):
        return "FISHMANISLAND"
    elif (654 <= chapter <= 699):
        return "PUNKHAZARD"
    elif (700 <= chapter <= 801):
        return "DRESSROSA"
    elif (802 <= chapter <= 824):
        return "ZOU"
    elif (825 <= chapter <= 902):
        return "WCI"
    elif (903 <= chapter <= 908):
        return "REVERIE"
    elif (909 <= chapter <= 1057):
        return "WANOCOUNTRY"
    elif (1058 <= chapter <= 1125):
        return "EGGHEAD"
    elif (1126 <= chapter):
        return "ELBAF"

# Get all character pages from categories by gender
def get_character_pages():
    pages = set()
    categories = ["Category:Male Characters", "Category:Female Characters"]
    gender = True # False for male, True for female
    for cat in categories:
        gender = not gender
        params = {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": cat,
            "cmtype": "page",
            "cmlimit": 500,
            "format": "json"
        }
        while True:
            res = requests.get(API_URL, params=params).json()
            members = res["query"]["categorymembers"]
            for m in members:
                pages.add((m["title"], gender))
            if "continue" in res:
                params.update(res["continue"])
            else:
                break
    return list(pages)

def get_character_data(title, _gender):
    params = {
        "action": "parse",
        "page": title,
        "prop": "text",
        "format": "json"
    }
    res = requests.get(API_URL, params=params).json()
    html = res.get("parse", {}).get("text", {}).get("*", "")
    soup = BeautifulSoup(html, "html.parser")

    name = soup.select_one('span.mw-page-title-main')
    name = name.get_text(strip=True) if name else title

    def get_data(field):
        elem = soup.select_one(field)
        if elem:
            return elem.get_text(strip=True)
        return False
    
    if (_gender): 
        gender = "Female" 
    else: 
        gender = "Male"

    affiliation = get_data('div[data-source="affiliation"] > div > a')
    devil_fruit = get_data('div[data-source="dftype"] > div > a')
    haki = get_data('span[id="Haki"]')
    bounty = get_data('div[data-source="bounty"] > div')
    height = get_data('div[data-source="height"] > div')
    origin = get_data('div[data-source="origin"] > div > a')
    first_arc = get_data('div[data-source="first"] > div > a')

    if (not devil_fruit): devil_fruit = "None"
    if (not haki): haki = "None"
    if (not bounty): 
        bounty = 0
    else:
        bounty = re.findall("(\d{1,3}(,\d{3})*(\.\d+)?)", str(bounty))[0][0]
        bounty = int(bounty.replace(',', ''))



    height = re.findall("\d{1,} cm", str(height))[0]
    height = re.findall("\d{1,}", height)[0]
    
    introduced_chapter = int(first_arc.replace("Chapter ", ""))
    first_arc = determineArc(introduced_chapter)
    return {
        'name': name,
        'gender': gender,
        'affiliation': affiliation,
        'devil_fruit': devil_fruit,
        'haki': haki,
        'bounty': bounty,
        'height': height,
        'origin': origin,
        'first_arc': first_arc,
    }

def main():
    characters = get_character_pages()
    print(f"Found {len(characters)} characters")

    all_data = []
    for i, char_info in enumerate(characters, start=1):
        char = char_info[0]
        gender = char_info[1]
        print(f"[{i}/{len(characters)}] Fetching {char}")
        try:
            data = get_character_data(char, gender)
            all_data.append(data)
        except Exception as e:
            print(f"Error fetching {char}: {e}")
        time.sleep(0.1)

    with open("one_piece_characters.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "gender", "affiliation", "devil_fruit", "haki", "bounty", "height", "origin", "first_arc"])
        writer.writeheader()
        writer.writerows(all_data)

    print("Done! Saved to one_piece_characters.csv")

if __name__ == "__main__":
    main()