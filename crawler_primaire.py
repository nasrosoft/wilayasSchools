import requests
import json
import time
from typing import List, Dict, Optional

class AlgerianSchoolsCrawler:
    """Crawler for collecting Algerian school data from your.target.site.url"""
    
    BASE_URL = "https://your.target.site.url"
    
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "X-Requested-With": "XMLHttpRequest",
        "Origin": "https://your.target.site.url",
        "Referer": "https://your.target.site.url/inscription_primaire",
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
        """
        Initialize the crawler
        
        Args:
            delay: Delay in seconds between requests (default: 1.5)
            debug: Enable debug mode to print API responses
        """
        self.delay = delay
        self.debug = debug
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)
        
    def get_communes(self, wilaya_code: str) -> Optional[List[Dict]]:
        """
        Fetch communes list for a given wilaya
        
        Args:
            wilaya_code: Two-digit wilaya code (e.g., "08")
            
        Returns:
            List of commune dictionaries with 'val' (code) and 'text' (name)
        """
        url = f"{self.BASE_URL}/get_communes_wil"
        payload = f"wil={wilaya_code}"
        
        try:
            response = self.session.post(url, data=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if self.debug:
                print(f"\n[DEBUG] Communes API response for wilaya {wilaya_code}:")
                print(json.dumps(data, ensure_ascii=False, indent=2)[:500])
            
            # Filter out the empty option (first item with val="")
            if isinstance(data, list):
                return [c for c in data if c.get('val', '') != '']
            else:
                return []
        except Exception as e:
            print(f"Error fetching communes for wilaya {wilaya_code}: {e}")
            return None
    
    def get_schools(self, commune_code: str, type_e: int = 1, handicape: int = 0) -> Optional[List[Dict]]:
        """
        Fetch schools for a given commune
        
        Args:
            commune_code: Commune code (e.g., "0801" for Béchar)
            type_e: School type (1 for primary)
            handicape: Handicap filter (0 for regular schools)
            
        Returns:
            List of schools or None if request fails
        """
        url = f"{self.BASE_URL}/get_etabs1"
        payload = f"com={commune_code}&typeE={type_e}&handicape={handicape}"
        
        try:
            response = self.session.post(url, data=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if self.debug and data:
                print(f"\n[DEBUG] Schools API response for commune {commune_code}:")
                print(json.dumps(data, ensure_ascii=False, indent=2)[:500])
            
            # Extract the schools list from the response
            # API returns: {"etab": [{"val": "...", "text": "..."}, ...]}
            if isinstance(data, dict) and 'etab' in data:
                return data['etab']
            elif isinstance(data, list):
                return data
            else:
                return []
        except Exception as e:
            print(f"Error fetching schools for commune {commune_code}: {e}")
            return None
    
    def generate_commune_code(self, wilaya_code: str, commune_num: int) -> str:
        """
        Generate commune code from wilaya code and commune number
        Format: [2-digit wilaya][2-digit commune number]
        Example: Wilaya 08 + Commune 01 = "0801"
        
        Args:
            wilaya_code: Two-digit wilaya code (e.g., "08")
            commune_num: Commune sequence number (e.g., 1, 2, 3...)
            
        Returns:
            Four-digit commune code (e.g., "0801")
        """
        return f"{wilaya_code}{commune_num:02d}"
    
    def crawl_all_schools(self) -> List[Dict]:
        """
        Crawl all schools from all wilayas and communes
        
        Returns:
            List of structured school data
        """
        all_data = []
        total_schools = 0
        
        print("Starting Algerian Schools Crawler...")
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
                
                # Fetch schools for this commune
                schools = self.get_schools(commune_code)
                time.sleep(self.delay)
                
                if schools and len(schools) > 0:
                    print(f" - {len(schools)} schools")
                    
                    # Structure the data
                    structured_schools = []
                    for school in schools:
                        # API returns: {"val": "school_code", "text": "school_name"}
                        structured_schools.append({
                            "code": school.get('val', ''),
                            "name": school.get('text', ''),
                            "type": "ابتدائية",  # Primary school (typeE=1)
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
        print(f"  Total schools collected: {total_schools}")
        print("=" * 60)
        
        return all_data
    
    def save_to_json(self, data: List[Dict], filename: str = "schools_data.json"):
        """
        Save data to JSON file
        
        Args:
            data: School data to save
            filename: Output filename
        """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"\n✓ Data saved to {filename}")
            print(f"  Total entries: {len(data)}")
            print(f"  File size: {os.path.getsize(filename) / 1024:.2f} KB")
        except Exception as e:
            print(f"\n✗ Error saving to JSON: {e}")
    
    def test_single_commune(self, wilaya_code: str = "08", commune_code: str = "0801"):
        """
        Test fetching data for a single commune (for debugging)
        
        Args:
            wilaya_code: Wilaya code to test
            commune_code: Commune code to test (default: "0801" for Béchar)
        """
        print(f"Testing commune: Wilaya {wilaya_code}, Commune code {commune_code}")
        print("=" * 60)
        
        # Test communes endpoint
        print("\n1. Fetching communes list...")
        communes = self.get_communes(wilaya_code)
        if communes:
            print(f"✓ Wilaya has {len(communes)} communes")
            if self.debug and len(communes) > 0:
                print("\nFirst commune structure:")
                print(json.dumps(communes[0], ensure_ascii=False, indent=2))
        
        # Test schools endpoint
        print(f"\n2. Fetching schools for commune {commune_code}...")
        schools = self.get_schools(commune_code)
        if schools:
            print(f"✓ Received {len(schools)} schools")
            if self.debug and len(schools) > 0:
                print("\nFirst school structure:")
                print(json.dumps(schools[0], ensure_ascii=False, indent=2))
        else:
            print("✗ No schools received")


def main():
    """Main execution function"""
    import sys
    
    # Check if test mode is requested
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        print("Running in TEST mode...\n")
        crawler = AlgerianSchoolsCrawler(delay=1.5, debug=True)
        crawler.test_single_commune("08", "0801")  # Test Béchar
        return
    
    # Normal crawling mode
    crawler = AlgerianSchoolsCrawler(delay=1.5, debug=False)
    
    # Crawl all schools
    schools_data = crawler.crawl_all_schools()
    
    # Save to JSON
    crawler.save_to_json(schools_data, "schools_data.json")


if __name__ == "__main__":
    main()