import requests
import json
import time
import csv
from typing import List, Dict

class AlgeriaHighSchoolsCrawler:
    """
    Crawler for Algeria high schools (cycle=3) using browser cookies
    """
    
    def __init__(self, cookies_dict: Dict[str, str]):
        """
        Initialize with cookies from your browser
        
        To get cookies:
        1. Open https://your.target.site.url/# in your browser
        2. Open DevTools (F12) -> Application/Storage -> Cookies
        3. Copy the values for: ci_session, csrf_cookie_name, TS01a8cae7
        """
        self.base_url = "https://your.target.site.url"
        self.session = requests.Session()
        
        # Set cookies from browser
        for key, value in cookies_dict.items():
            self.session.cookies.set(key, value)
        
        # Headers matching browser request
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'Accept-Language': 'en-GB,en;q=0.9,fr-DZ;q=0.8,fr;q=0.7,en-US;q=0.6',
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'Origin': 'https://your.target.site.url',
            'Referer': 'https://your.target.site.url/#',
            'X-Requested-With': 'XMLHttpRequest',
            'sec-ch-ua': '"Chromium";v="142", "Google Chrome";v="142", "Not_A Brand";v="99"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
        })
        
        # Wilaya names
        self.wilayas = {
            '01': 'Adrar', '02': 'Chlef', '03': 'Laghouat', '04': 'Oum El Bouaghi',
            '05': 'Batna', '06': 'Béjaïa', '07': 'Biskra', '08': 'Béchar',
            '09': 'Blida', '10': 'Bouira', '11': 'Tamanrasset', '12': 'Tébessa',
            '13': 'Tlemcen', '14': 'Tiaret', '15': 'Tizi Ouzou', '16': 'Alger',
            '17': 'Djelfa', '18': 'Jijel', '19': 'Sétif', '20': 'Saïda',
            '21': 'Skikda', '22': 'Sidi Bel Abbès', '23': 'Annaba', '24': 'Guelma',
            '25': 'Constantine', '26': 'Médéa', '27': 'Mostaganem', '28': 'M\'Sila',
            '29': 'Mascara', '30': 'Ouargla', '31': 'Oran', '32': 'El Bayadh',
            '33': 'Illizi', '34': 'Bordj Bou Arreridj', '35': 'Boumerdès',
            '36': 'El Tarf', '37': 'Tindouf', '38': 'Tissemsilt', '39': 'El Oued',
            '40': 'Khenchela', '41': 'Souk Ahras', '42': 'Tipaza', '43': 'Mila',
            '44': 'Aïn Defla', '45': 'Naâma', '46': 'Aïn Témouchent',
            '47': 'Ghardaïa', '48': 'Relizane', '49': 'Timimoun', '50': 'Bordj Badji Mokhtar',
            '51': 'Ouled Djellal', '52': 'Béni Abbès', '53': 'In Salah',
            '54': 'In Guezzam', '55': 'Touggourt', '56': 'Djanet', '57': 'El M\'Ghair',
            '58': 'El Meniaa'
        }
    
    def get_communes(self, wilaya: str) -> List[Dict]:
        """Get communes for a wilaya"""
        try:
            url = f"{self.base_url}/getCommune"
            # Try using form data dict instead of string
            payload = {'wilaya': wilaya}
            
            response = self.session.post(url, data=payload)
            
            print(f"  DEBUG: Status={response.status_code}, Content-Type={response.headers.get('Content-Type', 'N/A')}")
            print(f"  DEBUG: Response length={len(response.text)} chars")
            print(f"  DEBUG: First 300 chars: {response.text[:300]}")
            
            if response.status_code == 200 and 'application/json' in response.headers.get('Content-Type', ''):
                communes = response.json()
                # Filter out empty values
                if isinstance(communes, list):
                    return [c for c in communes if isinstance(c, dict) and c.get('val', '')]
                return []
            else:
                print(f"  ⚠ Error getting communes for {wilaya}: {response.status_code}")
                return []
        except Exception as e:
            print(f"  ✗ Exception getting communes for {wilaya}: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def get_schools(self, commune: str, cycle: str = "3") -> List[Dict]:
        """Get schools for a commune and cycle"""
        try:
            url = f"{self.base_url}/getEtabs"
            payload = f"commune={commune}&cycle={cycle}"
            
            response = self.session.post(url, data=payload)
            
            if response.status_code == 200 and 'application/json' in response.headers.get('Content-Type', ''):
                return response.json()
            else:
                return []
        except Exception as e:
            print(f"    Error getting schools: {e}")
            return []
    
    def crawl_wilaya(self, wilaya_code: str) -> List[Dict]:
        """Crawl all high schools for one wilaya"""
        wilaya_name = self.wilayas.get(wilaya_code, f"Wilaya {wilaya_code}")
        print(f"\n{'='*60}")
        print(f"Wilaya {wilaya_code}: {wilaya_name}")
        print(f"{'='*60}")
        
        all_schools = []
        
        # Get communes
        communes = self.get_communes(wilaya_code)
        if not communes:
            print(f"  No communes found")
            return all_schools
        
        print(f"  Found {len(communes)} communes")
        
        # Get schools for each commune
        for commune in communes:
            commune_code = commune.get('val', '')
            commune_name = commune.get('text', '')
            
            if not commune_code:
                continue
            
            print(f"  → {commune_name} ({commune_code})... ", end="", flush=True)
            
            schools = self.get_schools(commune_code, "3")
            
            if schools:
                print(f"{len(schools)} schools")
                for school in schools:
                    all_schools.append({
                        'wilaya_code': wilaya_code,
                        'wilaya_name': wilaya_name,
                        'commune_code': commune_code,
                        'commune_name': commune_name,
                        'school_code': school.get('val', ''),
                        'school_name': school.get('text', ''),
                        'cycle': '3',
                        'cycle_name': 'High School (Secondaire)'
                    })
            else:
                print("0 schools")
            
            time.sleep(0.3)  # Rate limiting
        
        return all_schools
    
    def crawl_all(self, wilaya_codes: List[str] = None) -> List[Dict]:
        """Crawl all or specific wilayas"""
        if wilaya_codes is None:
            wilaya_codes = list(self.wilayas.keys())
        
        all_data = []
        
        print("="*60)
        print("Algeria High Schools Crawler - Cycle 3")
        print("="*60)
        
        for wilaya_code in wilaya_codes:
            data = self.crawl_wilaya(wilaya_code)
            all_data.extend(data)
            time.sleep(1)  # Rate limiting between wilayas
        
        return all_data
    
    def save_results(self, data: List[Dict], base_filename: str = "algeria_high_schools"):
        """Save to JSON and CSV"""
        if not data:
            print("\n⚠ No data to save")
            return
        
        # Save JSON
        json_file = f"{base_filename}.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"\n✓ Saved to: {json_file}")
        
        # Save CSV
        csv_file = f"{base_filename}.csv"
        with open(csv_file, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
        print(f"✓ Saved to: {csv_file}")
        
        print(f"\nTotal high schools collected: {len(data)}")


def main():
    """
    Main function - YOU NEED TO UPDATE THE COOKIES!
    """
    
    print("="*60)
    print("IMPORTANT: Update cookies before running!")
    print("="*60)
    print("\nTo get cookies from your browser:")
    print("1. Open https://your.target.site.url/# in Chrome")
    print("2. Press F12 to open DevTools")
    print("3. Go to Application tab -> Cookies")
    print("4. Copy values for: ci_session, csrf_cookie_name, TS01a8cae7")
    print("5. Update the cookies_dict below\n")
    
    # UPDATE THESE COOKIES FROM YOUR BROWSER!
    cookies_dict = {
        'ci_session': '#',
        'csrf_cookie_name': '#',
        'TS01a8cae7': '#',
        'SERVER_USED': '#',
        'Path': '/',
    }
    
    # Check if cookies are set
    if 'YOUR_CI_SESSION_HERE' in cookies_dict.values():
        print("⚠ ERROR: Please update the cookies in the script first!")
        print("   Look for 'cookies_dict' in the code and add your browser cookies.\n")
        return
    
    # Create crawler
    crawler = AlgeriaHighSchoolsCrawler(cookies_dict)
    
    # Test with Béchar first
    print("\nTesting with Béchar (08)...")
    test_data = crawler.crawl_all(['08'])
    
    if test_data:
        print(f"\n✓ Test successful! Found {len(test_data)} high schools in Béchar")
        crawler.save_results(test_data, "bechar_high_schools_cycle3")
        
        # Ask to continue with all wilayas
        print("\n" + "="*60)
        response = input("Continue with all 58 wilayas? (y/n): ")
        if response.lower() == 'y':
            all_data = crawler.crawl_all()
            crawler.save_results(all_data, "algeria_high_schools_cycle3")
    else:
        print("\n✗ Test failed. Please check:")
        print("  1. Cookies are correctly copied from browser")
        print("  2. Cookies are not expired (visit the site in browser first)")
        print("  3. Internet connection is working")


if __name__ == "__main__":
    main()
