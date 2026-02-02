import requests
import json
import time
import os
from typing import List, Dict, Optional

class AlgerianHighSchoolsCrawler:
    """Crawler for collecting Algerian high school data (cycle=3)"""
    
    BASE_URL = "https://your.target.site.url"
    
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "X-Requested-With": "XMLHttpRequest",
        "Origin": "https://your.target.site.url",
        "Referer": "https://your.target.site.url/#",
    }
    
    # Wilaya names (01-58)
    WILAYA_NAMES = {
        "01": "Adrar", "02": "Chlef", "03": "Laghouat", "04": "Oum El Bouaghi",
        "05": "Batna", "06": "Béjaïa", "07": "Biskra", "08": "Béchar",
        "09": "Blida", "10": "Bouira", "11": "Tamanrasset", "12": "Tébessa",
        "13": "Tlemcen", "14": "Tiaret", "15": "Tizi Ouzou", "16": "Alger",
        "17": "Djelfa", "18": "Jijel", "19": "Sétif", "20": "Saïda",
        "21": "Skikda", "22": "Sidi Bel Abbès", "23": "Annaba", "24": "Guelma",
        "25": "Constantine", "26": "Médéa", "27": "Mostaganem", "28": "M'Sila",
        "29": "Mascara", "30": "Ouargla", "31": "Oran", "32": "El Bayadh",
        "33": "Illizi", "34": "Bordj Bou Arréridj", "35": "Boumerdès", "36": "El Tarf",
        "37": "Tindouf", "38": "Tissemsilt", "39": "El Oued", "40": "Khenchela",
        "41": "Souk Ahras", "42": "Tipaza", "43": "Mila", "44": "Aïn Defla",
        "45": "Naâma", "46": "Aïn Témouchent", "47": "Ghardaïa", "48": "Relizane",
        "49": "Timimoun", "50": "Bordj Badji Mokhtar", "51": "Ouled Djellal",
        "52": "Béni Abbès", "53": "In Salah", "54": "In Guezzam",
        "55": "Touggourt", "56": "Djanet", "57": "El M'Ghair", "58": "El Meniaa"
    }
    
    def __init__(self, delay: float = 1.5, debug: bool = False):
        self.delay = delay
        self.debug = debug
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)
        
    def get_communes(self, wilaya_code: str) -> Optional[List[Dict]]:
        """Fetch communes list for a given wilaya"""
        url = f"{self.BASE_URL}/get_communes_wil"
        payload = f"wil={wilaya_code}"
        
        try:
            response = self.session.post(url, data=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if self.debug:
                print(f"\n[DEBUG] Communes API response for wilaya {wilaya_code}:")
                print(json.dumps(data, ensure_ascii=False, indent=2)[:500])
            
            # Filter out the empty option
            if isinstance(data, list):
                return [c for c in data if c.get('val', '') != '']
            else:
                return []
        except Exception as e:
            print(f"Error fetching communes for wilaya {wilaya_code}: {e}")
            return None
    
    def get_schools(self, commune_code: str, cycle: int = 3) -> Optional[List[Dict]]:
        """
        Fetch high schools for a given commune
        cycle=3 for high schools (Secondaire)
        """
        url = f"{self.BASE_URL}/getEtabs"
        payload = f"commune={commune_code}&cycle={cycle}"
        
        try:
            response = self.session.post(url, data=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if self.debug and data:
                print(f"\n[DEBUG] Schools API response for commune {commune_code}:")
                print(json.dumps(data, ensure_ascii=False, indent=2)[:500])
            
            # Return the schools list
            if isinstance(data, list):
                return data
            else:
                return []
        except Exception as e:
            print(f"Error fetching schools for commune {commune_code}: {e}")
            return None
    
    def crawl_all_schools(self) -> List[Dict]:
        """Crawl all high schools from all wilayas and communes"""
        all_data = []
        total_schools = 0
        
        print("Starting Algerian High Schools Crawler (Cycle 3)...")
        print("=" * 60)
        
        # Loop through all wilayas (01 to 58)
        for wilaya_num in range(1, 59):
            wilaya_code = f"{wilaya_num:02d}"
            wilaya_name = self.WILAYA_NAMES.get(wilaya_code, f"Wilaya {wilaya_code}")
            
            print(f"\n[Wilaya {wilaya_code}] {wilaya_name}")
            print("-" * 60)
            
            # Fetch communes list for this wilaya
            communes = self.get_communes(wilaya_code)
            time.sleep(self.delay)
            
            if not communes or len(communes) == 0:
                print(f"  ⚠ No communes found or error occurred")
                continue
            
            print(f"  Found {len(communes)} communes")
            
            # Loop through each commune
            for commune in communes:
                commune_code = commune.get('val', '')
                commune_name = commune.get('text', 'Unknown')
                
                if not commune_code:
                    continue
                
                print(f"    → {commune_name} (code: {commune_code})", end="", flush=True)
                
                # Fetch high schools for this commune
                schools = self.get_schools(commune_code, cycle=3)
                time.sleep(self.delay)
                
                if schools and len(schools) > 0:
                    print(f" - {len(schools)} schools")
                    
                    # Structure the data
                    structured_schools = []
                    for school in schools:
                        structured_schools.append({
                            "code": school.get('val', ''),
                            "name": school.get('text', ''),
                            "type": "ثانوية",  # High school
                        })
                    
                    all_data.append({
                        "wilaya_code": wilaya_code,
                        "wilaya": wilaya_name,
                        "commune_code": commune_code,
                        "commune": commune_name,
                        "schools": structured_schools
                    })
                    
                    total_schools += len(schools)
                else:
                    print(" - 0 schools")
        
        print("\n" + "=" * 60)
        print(f"✓ Crawling complete!")
        print(f"  Total wilayas processed: 58")
        print(f"  Total high schools collected: {total_schools}")
        print("=" * 60)
        
        return all_data
    
    def save_to_json(self, data: List[Dict], filename: str = "high_schools_cycle3.json"):
        """Save data to JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"\n✓ Data saved to {filename}")
            print(f"  Total entries: {len(data)}") 
            if os.path.exists(filename):
                print(f"  File size: {os.path.getsize(filename) / 1024:.2f} KB")
        except Exception as e:
            print(f"\n✗ Error saving to JSON: {e}")


def main():
    """Main execution function"""
    import sys
    
    # Check if test mode is requested
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        print("Running in TEST mode with Béchar only...\\n")
        crawler = AlgerianHighSchoolsCrawler(delay=1.5, debug=True)
        
        # Test with Béchar
        wilaya_code = "08"
        communes = crawler.get_communes(wilaya_code)
        if communes:
            print(f"Found {len(communes)} communes in Béchar")
            # Test first commune
            if len(communes) > 0:
                test_commune = communes[0]
                schools = crawler.get_schools(test_commune['val'], cycle=3)
                if schools:
                    print(f"Found {len(schools)} high schools in {test_commune['text']}")
        return
    
    # Normal crawling mode
    crawler = AlgerianHighSchoolsCrawler(delay=1.5, debug=False)
    
    # Crawl all high schools
    schools_data = crawler.crawl_all_schools()
    
    # Save to JSON
    crawler.save_to_json(schools_data, "algeria_high_schools_cycle3.json")


if __name__ == "__main__":
    main()
