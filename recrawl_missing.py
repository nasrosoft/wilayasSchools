"""
Re-crawl specific wilayas to fill in missing data
"""

from crawler_selenium import AlgeriaHighSchoolsSeleniumCrawler
import json

def recrawl_specific_wilayas(wilaya_codes):
    """Re-crawl specific wilayas"""
    
    print("="*60)
    print("Re-crawling Missing Data")
    print("="*60)
    
    crawler = None
    try:
        crawler = AlgeriaHighSchoolsSeleniumCrawler(headless=False)
        
        # Crawl with login wait
        data = crawler.crawl_all(wilaya_codes, save_progress=False, wait_for_login=True)
        
        if data:
            # Save results
            filename = f"recrawled_wilayas_{'_'.join(wilaya_codes)}.json"
            crawler.save_results(data, filename)
            print(f"\n✓ Re-crawled {len(data)} communes successfully!")
            print(f"\nYou can now merge this data with your existing files.")
        else:
            print("\n⚠ No data collected")
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if crawler:
            crawler.close()


if __name__ == "__main__":
    # Re-crawl wilaya 01 (Adrar) and 31 (Oran) to get complete data
    print("\nThis will re-crawl wilayas 01 (Adrar) and 31 (Oran)")
    print("to fill in the missing data from the first communes.\n")
    
    input("Press ENTER to start...")
    
    recrawl_specific_wilayas(['01', '31'])
