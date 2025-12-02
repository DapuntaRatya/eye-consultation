import requests
import json

def main():
    r = requests.Session()
    response = r.get(
        "https://data.cdc.gov/api/views/tdbk-8ubw/rows.json?accessType=DOWNLOAD",
        allow_redirects=True
    )
    response.raise_for_status()  # optional, biar ketahuan kalau request gagal

    response_json = response.json()

    # Simpan ke file dalam format JSON rapi
    with open("dataset_1.json", "w", encoding="utf-8") as f:
        json.dump(response_json, f, indent=4)  # <- ini yang bikin { } bertingkat

    print("Data berhasil disimpan ke dataset_1.json")

if __name__ == '__main__':
    main()
