import requests, re, json

class Scraper():

    def __init__(self):
        self.r = requests.Session()
        self.headers_get = {
            'accept':'application/json',
            'api-user-agent':'query-service-ui (https://query.wikidata.org)',
            'referer':'https://query.wikidata.org/',
            'sec-ch-ua':'"Chromium";v="142", "Google Chrome";v="142", "Not_A Brand";v="99"',
            'sec-ch-ua-mobile':'?0',
            'sec-ch-ua-platform':'"Windows"',
            'user-agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36',
            'x-requested-with':'XMLHttpRequest',
        }

    def MainPage(self):
        base_url = 'https://query.wikidata.org/#SELECT%20%3Fdisease%20%3FdiseaseLabel%20%3Fsymptom%20%3FsymptomLabel%20WHERE%20%7B%0A%20%20%3Fdisease%20wdt%3AP780%20%3Fsymptom%20.%20%20%20%20%20%20%20%20%20%20%20%20%23%20has%20symptom%0A%20%20FILTER%20%28%0A%20%20%20%20EXISTS%20%7B%20%3Fdisease%20wdt%3AP279%2a%20wd%3AQ3041498%20%7D%20%20%20%20%20%20%20%20%23%20disease%20%E2%8A%86%20eye%20disease%0A%20%20%20%20%7C%7C%20EXISTS%20%7B%0A%20%20%20%20%20%20%3Fdisease%20wdt%3AP31%20%3Fklass%20.%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%23%20instance%20of%20%E2%80%A6%0A%20%20%20%20%20%20%3Fklass%20%20wdt%3AP279%2a%20wd%3AQ3041498%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%23%20%E2%80%A6%20subclass%20of%20eye%20disease%0A%20%20%20%20%7D%0A%20%20%29%0A%20%20SERVICE%20wikibase%3Alabel%20%7B%20bd%3AserviceParam%20wikibase%3Alanguage%20%22id%2Cen%22.%20%7D%0A%7D '
        url = 'https://query.wikidata.org/sparql?query=SELECT%20%3Fdisease%20%3FdiseaseLabel%20%3Fsymptom%20%3FsymptomLabel%20WHERE%20%7B%0A%20%20%3Fdisease%20wdt%3AP780%20%3Fsymptom%20.%20%20%20%20%20%20%20%20%20%20%20%20%23%20has%20symptom%0A%20%20FILTER%20(%0A%20%20%20%20EXISTS%20%7B%20%3Fdisease%20wdt%3AP279*%20wd%3AQ3041498%20%7D%20%20%20%20%20%20%20%20%23%20disease%20%E2%8A%86%20eye%20disease%0A%20%20%20%20%7C%7C%20EXISTS%20%7B%0A%20%20%20%20%20%20%3Fdisease%20wdt%3AP31%20%3Fklass%20.%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%23%20instance%20of%20%E2%80%A6%0A%20%20%20%20%20%20%3Fklass%20%20wdt%3AP279*%20wd%3AQ3041498%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%23%20%E2%80%A6%20subclass%20of%20eye%20disease%0A%20%20%20%20%7D%0A%20%20)%0A%20%20SERVICE%20wikibase%3Alabel%20%7B%20bd%3AserviceParam%20wikibase%3Alanguage%20%22id%2Cen%22.%20%7D%0A%7D'
        payload = {
            'query':'SELECT%20%3Fdisease%20%3FdiseaseLabel%20%3Fsymptom%20%3FsymptomLabel%20WHERE%20%7B%0A%20%20%3Fdisease%20wdt%3AP780%20%3Fsymptom%20.%20%20%20%20%20%20%20%20%20%20%20%20%23%20has%20symptom%0A%20%20FILTER%20(%0A%20%20%20%20EXISTS%20%7B%20%3Fdisease%20wdt%3AP279*%20wd%3AQ3041498%20%7D%20%20%20%20%20%20%20%20%23%20disease%20%E2%8A%86%20eye%20disease%0A%20%20%20%20%7C%7C%20EXISTS%20%7B%0A%20%20%20%20%20%20%3Fdisease%20wdt%3AP31%20%3Fklass%20.%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%23%20instance%20of%20%E2%80%A6%0A%20%20%20%20%20%20%3Fklass%20%20wdt%3AP279*%20wd%3AQ3041498%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%23%20%E2%80%A6%20subclass%20of%20eye%20disease%0A%20%20%20%20%7D%0A%20%20)%0A%20%20SERVICE%20wikibase%3Alabel%20%7B%20bd%3AserviceParam%20wikibase%3Alanguage%20%22id%2Cen%22.%20%7D%0A%7D'
        }
        response = self.r.get(url, json=payload, headers=self.headers_get, allow_redirects=True)
        response_json = response.json()
        return(response_json)

    def SanitizeData1(self, data1_raw):
        new_data = []
        bindings = data1_raw['results']['bindings']
        for i in bindings:
            format_data = {
                'disease' : i['diseaseLabel']['value'],
                'disease_url' : i['disease']['value'],
                'symptom' : i['symptomLabel']['value'],
                'symptom_url' : i['symptom']['value'],
            }
            new_data.append(format_data)
        return(new_data)
    
    def CleaningData1(self, filename):
        with open(filename, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        grouped = {}

        for item in raw_data:
            d_name = item["disease"].lower().replace(' ','_').replace("'",'')
            d_url  = item["disease_url"]
            s_name = item["symptom"].lower().replace(' ','_').replace("'",'')
            s_url  = item["symptom_url"]

            key = (d_name, d_url)

            if key not in grouped:
                grouped[key] = {
                    "disease": {
                        "name": d_name,
                        "url": d_url,
                    },
                    "symptom": []
                }

            grouped[key]["symptom"].append({
                "name": s_name,
                "url": s_url,
            })

        result = list(grouped.values())
        with open("data1_grouped.json", "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=4)
        print(result)

    def ScrapMainWiki(self, url, tipe):
        code = url.split('/')[-1]
        next_url = f'https://www.wikidata.org/wiki/Special:EntityData/{code}.json'
        response = self.r.get(next_url, headers=self.headers_get, allow_redirects=True)
        response_json = response.json()
        parent = response_json['entities'][code]

        format_response = {
            f'{tipe}_id':code,
            f'{tipe}_name':[],
            f'{tipe}_alias':[],
            f'{tipe}_description':[],
        }

        for i in ['id', 'en']:

            try:
                name = parent['labels'][i]['value']
                format_response[f'{tipe}_name'].append(name.lower().replace(' ','_').replace("'",'').replace(',',';'))
            except Exception: pass
            try:
                descriptions = parent['descriptions'][i]['value']
                format_response[f'{tipe}_description'].append(descriptions.lower().replace(' ','_').replace("'",'').replace(',',';'))
            except Exception: pass
            try:
                aliases = parent['aliases'][i]
                alias = [j for j in aliases]
                for k in alias:
                    format_response[f'{tipe}_alias'].append(k['value'].lower().replace(' ','_').replace("'",'').replace(',',';'))
            except Exception: pass

        print(json.dumps(format_response, indent=4))
        return(format_response)

    def CleaningData2(self, filename):
        with open(filename, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        new_data = []
        
        for i in raw_data:

            new_format_data = {
                'disease_data':{},
                'symptom_data':[]
            }

            #--> scrap disease
            disease_url = i['disease']['url']
            raw_disease_data = self.ScrapMainWiki(disease_url, 'disease')
            new_format_data['disease_data'].update(raw_disease_data)

            #--> scrap symptom
            list_symptom_url = i['symptom']
            for symptom_url in list_symptom_url:
                raw_symptom_data = self.ScrapMainWiki(symptom_url['url'], 'symptom')
                new_format_data['symptom_data'].append(raw_symptom_data)
            
            new_data.append(new_format_data)

        with open("data1_final.json", "w", encoding="utf-8") as f:
            json.dump(new_data, f, ensure_ascii=False, indent=4)

if __name__ == '__main__':

    S = Scraper()

    # data1_raw = S.MainPage()
    # data1_sanitized = S.SanitizeData1(data1_raw)

    # print(data1_sanitized)
    # with open("data1_sanitized.json", "w", encoding="utf-8") as f:
    #     json.dump(data1_sanitized, f, indent=4)

    # data1_clean = S.CleaningData1('data1_clean.json')
    data2_clean = S.CleaningData2('json/data1_clean.json')