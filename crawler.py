import requests
import json
import time
import pandas as pd
from typing import List, Dict
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class AlgeriaEducationCrawler:
    """
    Crawler for Algeria education data from your.target.site.url
    """
    
    def __init__(self):
        self.base_url = "https://your.target.site.url"
        self.session = requests.Session()
        
        # Visit the main page first to establish session
        try:
            logger.info("Establishing session with website...")
            self.session.get(f"{self.base_url}/tahwilat#")
        except:
            pass
        
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'Accept-Language': 'ar,en-US;q=0.9,en;q=0.8',
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'Origin': 'https://your.target.site.url',
            'Referer': 'https://your.target.site.url/#',
            'X-Requested-With': 'XMLHttpRequest',
        })
        
        # Algeria wilayas (01-58)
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
        
        # Education cycles
        self.cycles = {
            '1': 'Primary School (Primaire)',
            '2': 'Middle School (Moyen)',
            '3': 'High School (Secondaire)'
        }
    
    def get_communes(self, wilaya_code: str) -> List[Dict]:
        """
        Fetch all communes for a given wilaya
        """
        try:
            url = f"{self.base_url}/get_communes_wil"
            
            # Use form data format matching the working example
            payload = f"wil={wilaya_code}"
            
            logger.debug(f"Requesting: {url} with payload: {payload}")
            
            response = self.session.post(url, data=payload)
            
            logger.debug(f"Response status: {response.status_code}")
            logger.debug(f"Response text: {response.text[:200]}")
            
            response.raise_for_status()
            
            communes = response.json()
            # Filter out empty options
            if isinstance(communes, list):
                communes = [c for c in communes if c.get('val', '') != '']
            logger.info(f"Found {len(communes)} communes for wilaya {wilaya_code}")
            return communes
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error for wilaya {wilaya_code}: {e}")
            logger.error(f"Response content: {response.text}")
            return []
        except Exception as e:
            logger.error(f"Error fetching communes for wilaya {wilaya_code}: {e}")
            return []
    
    def get_establishments(self, commune_code: str, cycle: str) -> List[Dict]:
        """
        Fetch all establishments for a given commune and cycle
        commune_code format: 0801 (08=wilaya, 01=commune)
        cycle: 1, 2, or 3
        """
        try:
            url = f"{self.base_url}/getEtabs"
            
            # Use form data format matching the working example: commune=0801&cycle=3
            payload = f"commune={commune_code}&cycle={cycle}"
            
            logger.debug(f"Requesting: {url} with payload: {payload}")
            
            response = self.session.post(url, data=payload)
            
            logger.debug(f"Response status: {response.status_code}")
            logger.debug(f"Response text: {response.text[:200]}")
            
            response.raise_for_status()
            
            establishments = response.json()
            if isinstance(establishments, list):
                logger.info(f"Found {len(establishments)} establishments for commune {commune_code}, cycle {cycle}")
            else:
                logger.info(f"Found establishments for commune {commune_code}, cycle {cycle}")
            return establishments if isinstance(establishments, list) else []
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error for commune {commune_code}, cycle {cycle}: {e}")
            logger.error(f"Response content: {response.text}")
            return []
        except Exception as e:
            logger.error(f"Error fetching establishments for commune {commune_code}, cycle {cycle}: {e}")
            return []
    
    def test_connection(self):
        """
        Test if we can connect to the API
        """
        logger.info("Testing API connection...")
        
        # Try to get communes for Béchar (08)
        communes = self.get_communes('08')
        
        if communes:
            logger.info(f"✓ Connection successful! Found {len(communes)} communes")
            logger.info(f"First commune: {communes[0]}")
            return True
        else:
            logger.error("✗ Connection failed or no data returned")
            return False
    
    def crawl_wilaya(self, wilaya_code: str, cycles: List[str] = ['1', '2', '3']) -> List[Dict]:
        """
        Crawl all data for a specific wilaya
        """
        all_data = []
        wilaya_name = self.wilayas.get(wilaya_code, f"Wilaya {wilaya_code}")
        
        logger.info(f"Starting crawl for {wilaya_name} ({wilaya_code})")
        
        # Get communes
        communes = self.get_communes(wilaya_code)
        
        if not communes:
            logger.warning(f"No communes found for wilaya {wilaya_code}")
            return all_data
        
        for commune in communes:
            commune_code = commune.get('val', '')
            commune_name = commune.get('text', '')
            
            if not commune_code:
                continue
            
            logger.info(f"Processing commune: {commune_name} ({commune_code})")
            
            # Get establishments for each cycle
            for cycle in cycles:
                establishments = self.get_establishments(commune_code, cycle)
                
                for etab in establishments:
                    record = {
                        'wilaya_code': wilaya_code,
                        'wilaya_name': wilaya_name,
                        'commune_code': commune_code,
                        'commune_name': commune_name,
                        'cycle': cycle,
                        'cycle_name': self.cycles.get(cycle, f"Cycle {cycle}"),
                        'establishment_code': etab.get('val', ''),
                        'establishment_name': etab.get('text', '')
                    }
                    all_data.append(record)
                
                # Be respectful with rate limiting
                time.sleep(0.3)
        
        logger.info(f"Completed crawl for {wilaya_name}. Total records: {len(all_data)}")
        return all_data
    
    def crawl_all(self, wilaya_codes: List[str] = None, cycles: List[str] = ['1', '2', '3']) -> pd.DataFrame:
        """
        Crawl all wilayas or specific ones
        """
        if wilaya_codes is None:
            wilaya_codes = list(self.wilayas.keys())
        
        all_data = []
        
        for wilaya_code in wilaya_codes:
            data = self.crawl_wilaya(wilaya_code, cycles)
            all_data.extend(data)
            
            # Rate limiting between wilayas
            time.sleep(1)
        
        df = pd.DataFrame(all_data)
        logger.info(f"Crawling completed. Total records: {len(df)}")
        return df
    
    def save_to_csv(self, df: pd.DataFrame, filename: str = 'algeria_education_data.csv'):
        """
        Save data to CSV file
        """
        if df.empty:
            logger.warning("DataFrame is empty, nothing to save")
            return
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        logger.info(f"Data saved to {filename}")
    
    def save_to_json(self, df: pd.DataFrame, filename: str = 'algeria_education_data.json'):
        """
        Save data to JSON file
        """
        if df.empty:
            logger.warning("DataFrame is empty, nothing to save")
            return
        df.to_json(filename, orient='records', force_ascii=False, indent=2)
        logger.info(f"Data saved to {filename}")


# Example usage
if __name__ == "__main__":
    crawler = AlgeriaEducationCrawler()
    
    # First test the connection
    print("=" * 60)
    print("Testing API Connection")
    print("=" * 60)
    if not crawler.test_connection():
        print("\n⚠️  Connection test failed. Please check:")
        print("1. Your internet connection")
        print("2. If the website is accessible: https://your.target.site.url")
        print("3. If you need to visit the site first in a browser")
        exit(1)
    
    # Crawl ALL Algeria - High Schools only (cycle=3)
    print("\n" + "=" * 60)
    print("Crawling ALL Algeria - High Schools (Cycle 3)")
    print("=" * 60)
    print("This will collect data for all 58 wilayas...")
    print("Please be patient, this may take a while.\n")
    
    df_high_schools = crawler.crawl_all(cycles=['3'])
    
    if not df_high_schools.empty:
        print("\n" + "=" * 60)
        print("✓ Crawling Complete!")
        print("=" * 60)
        print(f"Total high schools collected: {len(df_high_schools)}")
        print(f"\nBreakdown by wilaya:")
        print(df_high_schools.groupby('wilaya_name').size().sort_values(ascending=False))
        
        # Save results
        crawler.save_to_csv(df_high_schools, 'algeria_high_schools_cycle3.csv')
        crawler.save_to_json(df_high_schools, 'algeria_high_schools_cycle3.json')
        
        print("\n✓ Data saved to:")
        print("  - algeria_high_schools_cycle3.csv")
        print("  - algeria_high_schools_cycle3.json")
    else:
        print("\n⚠️  No data collected. Please check the API connection.")
