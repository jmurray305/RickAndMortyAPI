import requests
import pandas as pd
import time

baseurl = 'https://rickandmortyapi.com/api/'
endpoint = 'character'


def main_request(baseurl, endpoint, x, retries=3):
    url = baseurl + endpoint + f'?page={x}'
    for attempt in range(retries):
        r = requests.get(url)
        if r.status_code == 200:
            return r.json()
        elif r.status_code == 429:
            # Rate limited — wait and retry
            print(f"Rate limited on page {x}, retrying...")
            # time.sleep(2 ** attempt)  # Exponential backoff
            time.sleep(60)
        else:
            print(f"Unexpected status {r.status_code} for page {x}: {r.text}")
            return None
    raise Exception(f"Failed to fetch page {x} after {retries} retries")

def get_pages(response):
    return response['info']['pages']

def parse_json(response):
    if response is None:
        return []
    character_list = []
    for item in response['results']:
        char = {
            'id':      item['id'],
            'name':    item['name'],
            'status':  item['status'],
            'species': item['species'],
            'no_ep':   len(item['episode'])
        }
        character_list.append(char)
    return character_list

mainlist = []
data = main_request(baseurl, endpoint, 1)
total_pages = get_pages(data)
mainlist.extend(parse_json(data))

for x in range(2, total_pages + 1):
    print(f"Fetching page {x}/{total_pages}")
    mainlist.extend(parse_json(main_request(baseurl, endpoint, x)))

print(f"Total characters: {len(mainlist)}")

df = pd.DataFrame(mainlist)

df.to_csv('MainList.csv', index=False)
