"""
Algeria Schools Crawler - Selenium Edition
===========================================

A robust web crawler for collecting educational institution data from the
Algerian Ministry of Education website (your.target.site.url).

This crawler uses Selenium WebDriver to bypass WAF (Web Application Firewall)
protection by executing API calls through a real browser context.

**Key Features:**
- Bypasses WAF protection using real browser
- Supports batch processing (split into manageable chunks)
- Automatic progress saving after each wilaya
- Resume capability from any wilaya
- Manual login support with pause
- Robust error handling

**Usage:**
    # Test mode (Béchar only)
    python crawler_selenium.py
    
    # Batch 1: Wilayas 01-30
    python crawler_selenium.py --batch1
    
    # Batch 2: Wilayas 31-58
    python crawler_selenium.py --batch2
    
    # Resume from wilaya 25
    python crawler_selenium.py --from=25

**Requirements:**
    pip install selenium webdriver-manager

**Author:** Created for educational data collection
**License:** MIT
**Repository:** https://github.com/yourusername/wilayasSchools

**Technical Approach:**
The crawler uses Selenium to control a Chrome browser and executes JavaScript
fetch() calls from within the browser context. This approach:
1. Inherits all browser cookies and session tokens
2. Presents a legitimate browser fingerprint
3. Bypasses CSRF validation
4. Handles both JSON and HTML error responses gracefully

**Note:** This tool is for educational and research purposes. Please use
responsibly and respect the website's terms of service.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import json
import time

class AlgeriaHighSchoolsSeleniumCrawler:
    """
    Main crawler class for collecting Algeria school data using Selenium.
    
    This class implements a robust web scraping solution that bypasses WAF
    protection by using a real Chrome browser controlled by Selenium.
    
    Attributes:
        WILAYA_NAMES (dict): Mapping of wilaya codes (01-58) to names
        driver (WebDriver): Selenium WebDriver instance
        wait (WebDriverWait): Selenium wait helper
    
    Example:
        >>> crawler = AlgeriaHighSchoolsSeleniumCrawler(headless=False)
        >>> data = crawler.crawl_all(['08'])  # Crawl Béchar only
        >>> crawler.save_results(data, "bechar_schools.json")
        >>> crawler.close()
    """
    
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
    
    def __init__(self, headless=True):
        """
        Initialize the Selenium WebDriver with Chrome.
        
        Args:
            headless (bool): Run Chrome in headless mode (no GUI). 
                           Default is True. Set to False to see the browser.
        
        Raises:
            WebDriverException: If Chrome or ChromeDriver cannot be found
        """
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        try:
            # Try with webdriver-manager if available
            from webdriver_manager.chrome import ChromeDriverManager
            self.driver = webdriver.Chrome(ChromeDriverManager().install(), options=options)
        except:
            # Fall back to system chromedriver
            self.driver = webdriver.Chrome(options=options)
        
        self.driver.implicitly_wait(10)
        self.wait = WebDriverWait(self.driver, 10)
    
    def get_page_data_via_api(self, url, payload):
        """
        Execute an API call from within the browser context using JavaScript fetch().
        
        This method bypasses WAF protection by executing the API request through
        JavaScript in the browser, which inherits all cookies, session tokens,
        and browser fingerprints.
        
        Args:
            url (str): The API endpoint URL
            payload (str): Form data to send (e.g., "commune=0801&cycle=3")
        
        Returns:
            list or dict or None: Parsed JSON response from API, or None if error
        
        Note:
            If the API returns HTML instead of JSON (e.g., during session timeout),
            this method returns None instead of raising an exception.
        """
        script = f"""
        return fetch('{url}', {{
            method: 'POST',
            headers: {{
                'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
                'X-Requested-With': 'XMLHttpRequest'
            }},
            body: '{payload}'
        }}).then(async r => {{
            const text = await r.text();
            try {{
                return JSON.parse(text);
            }} catch(e) {{
                return {{error: true, response: text.substring(0, 200)}};
            }}
        }});
        """
        result = self.driver.execute_script(script)
        if isinstance(result, dict) and result.get('error'):
            return None
        return result
    
    def crawl_all(self, wilaya_codes=None, start_from=None, save_progress=True, wait_for_login=True):
        """
        Crawl all schools for specified wilayas.
        
        This is the main crawling method. It iterates through wilayas and communes,
        collecting school data via API calls executed in the browser context.
        
        Args:
            wilaya_codes (list, optional): List of wilaya codes to crawl (e.g., ['01', '08']).
                                         If None, crawls all 58 wilayas.
            start_from (str, optional): Wilaya code to resume from (e.g., '25').
                                       Useful for resuming interrupted crawls.
            save_progress (bool, optional): Save progress after each wilaya. Default True.
            wait_for_login (bool, optional): Pause for manual login before crawling. Default True.
        
        Returns:
            list: List of dictionaries containing school data. Each dict has:
                  - wilaya_code: Two-digit wilaya code
                  - wilaya_name: Name of the wilaya
                  - commune_code: Four-digit commune code
                  - commune_name: Name of the commune
                  - schools: List of school objects with 'code' and 'name'
        
        Example:
            >>> crawler = AlgeriaHighSchoolsSeleniumCrawler()
            >>> # Crawl wilayas 01-05
            >>> data = crawler.crawl_all(['01', '02', '03', '04', '05'])
            >>> # Resume from wilaya 25
            >>> data = crawler.crawl_all(start_from='25')
        """
        if wilaya_codes is None:
            wilaya_codes = [f"{i:02d}" for i in range(1, 59)]
        
        # Resume from specific wilaya if specified
        if start_from:
            try:
                start_idx = wilaya_codes.index(start_from)
                wilaya_codes = wilaya_codes[start_idx:]
                print(f"Resuming from wilaya {start_from}")
            except ValueError:
                print(f"Warning: wilaya {start_from} not found, starting from beginning")
        
        print("Opening website...")
        self.driver.get("https://your.target.site.url/tahwilat")
        time.sleep(3)  # Let page load
        
        # Wait for manual login if required
        if wait_for_login:
            print("\n" + "="*60)
            print("⏸️  PAUSED: Please login in the browser window")
            print("="*60)
            print("\n1. Enter your email and password in the Chrome window")
            print("2. Complete the login process")
            print("3. Press ENTER here when you're logged in and ready...\n")
            input("Press ENTER to continue...")
            print("\n✓ Starting crawl...\n")
            time.sleep(2)
        
        all_data = []
        
        for wilaya_code in wilaya_codes:
            wilaya_name = self.WILAYA_NAMES.get(wilaya_code, f"Wilaya {wilaya_code}")
            print(f"\n{'='*60}")
            print(f"Wilaya {wilaya_code}: {wilaya_name}")
            print(f"{'='*60}")
            
            # Get communes
            print("  Fetching communes...")
            try:
                communes = self.get_page_data_via_api(
                    "https://your.target.site.url/get_communes_wil",
                    f"wil={wilaya_code}"
                )
                
                if not isinstance(communes, list) or communes is None:
                    print("  ⚠ Failed to get communes (API error)")
                    continue
            except Exception as e:
                print(f"  ✗ Exception getting communes: {e}")
                continue
            
            communes = [c for c in communes if c.get('val', '')]
            print(f"  Found {len(communes)} communes")
            
            # Get schools for each commune
            for commune in communes:
                commune_code = commune['val']
                commune_name = commune['text']
                
                print(f"    → {commune_name} ({commune_code})... ", end="", flush=True)
                
                try:
                    schools = self.get_page_data_via_api(
                        "https://your.target.site.url/getEtabs",
                        f"commune={commune_code}&cycle=1"
                    )
                    
                    if isinstance(schools, list) and schools:
                        print(f"{len(schools)} schools")
                        all_data.append({
                            'wilaya_code': wilaya_code,
                            'wilaya_name': wilaya_name,
                            'commune_code': commune_code,
                            'commune_name': commune_name,
                            'schools': [{'code': s.get('val', ''), 'name': s.get('text', '')} for s in schools]
                        })
                    else:
                        print("0 schools")
                except Exception as e:
                    print(f"ERROR: {str(e)[:50]}")
                
                time.sleep(0.5)
            
            # Save progress after each wilaya
            if save_progress and all_data:
                self.save_results(all_data, f"progress_high_schools_{wilaya_codes[0]}_to_{wilaya_code}.json")
        
        return all_data
    
    def save_results(self, data, filename="algeria_high_schools_cycle3.json"):
        """Save results to JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"\n✓ Saved to: {filename}")
    
    def close(self):
        """Close browser"""
        self.driver.quit()


def main():
    """Main function"""
    import sys
    
    print("="*60)
    print("Algeria High Schools Crawler (Selenium)")
    print("="*60)
    print("\nThis uses a real browser to bypass WAF protection")
    print("Make sure you have Chrome and chromedriver installed\n")
    
    # Check for command line arguments
    batch = None
    start_from = None
    
    if len(sys.argv) > 1:
        if sys.argv[1] == '--batch1':
            batch = 1
        elif sys.argv[1] == '--batch2':
            batch = 2
        elif sys.argv[1].startswith('--from='):
            start_from = sys.argv[1].split('=')[1]
    
    crawler = None
    try:
        crawler = AlgeriaHighSchoolsSeleniumCrawler(headless=False)  # Set False to see browser
        
        if batch == 1:
            # Batch 1: Wilayas 01-30
            print("\n📦 BATCH 1: Crawling wilayas 01-30")
            wilaya_codes = [f"{i:02d}" for i in range(1, 31)]
            all_data = crawler.crawl_all(wilaya_codes, save_progress=True)
            crawler.save_results(all_data, "algeria_high_schools_batch1_01to30.json")
            print(f"\n✓ Batch 1 complete! Collected data from {len(all_data)} communes")
            
        elif batch == 2:
            # Batch 2: Wilayas 31-58
            print("\n📦 BATCH 2: Crawling wilayas 31-58")
            wilaya_codes = [f"{i:02d}" for i in range(31, 59)]
            all_data = crawler.crawl_all(wilaya_codes, save_progress=True)
            crawler.save_results(all_data, "algeria_high_schools_batch2_31to58.json")
            print(f"\n✓ Batch 2 complete! Collected data from {len(all_data)} communes")
            
        elif start_from:
            # Resume from specific wilaya
            print(f"\n🔄 Resuming from wilaya {start_from}")
            all_data = crawler.crawl_all(start_from=start_from, save_progress=True)
            crawler.save_results(all_data, f"algeria_high_schools_from_{start_from}.json")
            print(f"\n✓ Complete! Collected data from {len(all_data)} communes")
            
        else:
            # Test mode
            print("\nTesting with Béchar (08)...")
            test_data = crawler.crawl_all(['08'])
            
            if test_data and len(test_data) > 0:
                crawler.save_results(test_data, "bechar_high_schools_selenium.json")
                print(f"\n✓ Test successful! Found data for {len(test_data)} communes")
                print("\nTo crawl all wilayas in batches, run:")
                print("  python crawler_selenium.py --batch1  # Wilayas 01-30")
                print("  python crawler_selenium.py --batch2  # Wilayas 31-58")
            else:
                print("\n✗ Test failed")
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if crawler:
            crawler.close()


if __name__ == "__main__":
    main()
