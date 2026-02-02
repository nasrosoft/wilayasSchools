# Algeria Schools Crawler 🇩🇿

A Python-based web crawler for collecting educational institution data of Education website . This project demonstrates techniques for bypassing WAF (Web Application Firewall) protection using Selenium browser automation.

## 📊 Overview

This repository contains crawlers that collect comprehensive data about Algerian schools across all 58 wilayas:

- **Primary Schools** (ابتدائية - Cycle 1)
- **Middle Schools** (متوسط - Cycle 2)
- **High Schools** (ثانوية - Cycle 3)

The collected data includes school names, codes, communes, and wilaya information for all educational institutions in Algeria.

## 🚧 Challenge: WAF Protection

The target website implements WAF (Web Application Firewall) protection that blocks standard HTTP requests to certain endpoints. This project provides solutions for bypassing these restrictions ethically and responsibly for data collection purposes.

## 🛠️ Features

- ✅ **Selenium-based crawler** - Uses real browser to bypass WAF
- ✅ **Batch processing** - Split crawling into manageable chunks
- ✅ **Progress saving** - Automatic save after each wilaya
- ✅ **Resume capability** - Continue from where you left off
- ✅ **Error handling** - Robust handling of API failures
- ✅ **Manual login support** - Pause for authentication when needed

## 📁 Repository Structure

```
wilayasSchools/
├── crawler_selenium.py          # Main Selenium-based crawler (RECOMMENDED)
├── crawler_primaire.py          # Primary schools crawler (direct API)
├── crawler_high_schools.py      # High schools crawler (direct API)
├── crawler_with_cookies.py      # Cookie-based crawler (requires manual cookies)
├── recrawl_missing.py           # Tool to re-crawl specific wilayas
├── data/                        # Collected datasets
│   ├── high/                    # High schools data
│   └── middle/                  # Middle schools data
└── README.md                    # This file
```

## 🔧 Installation

### Prerequisites

- Python 3.8 or higher
- Google Chrome browser
- ChromeDriver (or use webdriver-manager)

### Install Dependencies

```bash
pip install selenium webdriver-manager
```

Or install from requirements:

```bash
pip install -r requirements.txt
```

## 🚀 Usage

### Option 1: Crawl with Selenium (Recommended)

The Selenium crawler uses a real Chrome browser to bypass WAF protection.

#### Test Mode (Béchar wilaya only):

```bash
python crawler_selenium.py
```

#### Batch Mode - Wilayas 01-30:

```bash
python crawler_selenium.py --batch1
```

#### Batch Mode - Wilayas 31-58:

```bash
python crawler_selenium.py --batch2
```

#### Resume from specific wilaya:

```bash
python crawler_selenium.py --from=25
```

### Important: Login Process

When you run the crawler, it will:

1. Open a Chrome browser window
2. Navigate to the website
3. **PAUSE** and wait for you to login
4. Display a message: "Press ENTER when you're logged in and ready..."
5. After you press ENTER, it starts crawling

### Option 2: Re-crawl Missing Data

If you need to re-crawl specific wilayas:

```bash
python recrawl_missing.py
```

Edit the script to specify which wilayas to re-crawl.

## 📊 Output Format

The crawler saves data in JSON format:

```json
[
  {
    "wilaya_code": "08",
    "wilaya_name": "Béchar",
    "commune_code": "0801",
    "commune_name": "بشار (BECHAR)",
    "schools": [
      {
        "code": "08013001",
        "name": "ثانوية الأمير عبد القادر"
      }
    ]
  }
]
```

## 🎯 Crawling Different School Types

### Primary Schools (Cycle 1)

```bash
python crawler_primaire.py
```

### High Schools (Cycle 3)

```bash
python crawler_selenium.py --batch1
```

To change the cycle in `crawler_selenium.py`, modify line 138:

```python
# For middle schools (Cycle 2):
f"commune={commune_code}&cycle=2"

# For high schools (Cycle 3):
f"commune={commune_code}&cycle=3"
```

## 🔒 Bypassing WAF Protection - Technical Details

### Why Standard Requests Fail

The target website uses WAF protection that:

- Validates browser fingerprints
- Checks for legitimate browser headers
- Requires valid session cookies
- Validates CSRF tokens
- Blocks automated HTTP clients

### Solution: Selenium with JavaScript Fetch

Our approach:

1. **Use real browser** - Selenium controls Chrome
2. **Execute JavaScript** - Run fetch() from browser context
3. **Inherit session** - Browser maintains cookies/tokens automatically
4. **Error handling** - Gracefully handle HTML responses

```python
def get_page_data_via_api(self, url, payload):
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
    return self.driver.execute_script(script)
```

## 📈 Performance

- **Speed**: ~0.5-1 second per commune
- **Batch 1 (30 wilayas)**: ~30-60 minutes
- **Batch 2 (28 wilayas)**: ~25-50 minutes
- **Total**: All 58 wilayas in ~1-2 hours

## ⚠️ Important Notes

### Rate Limiting

- Built-in delays: 0.5s between communes, 1s between wilayas
- Adjust delays if you encounter blocks

### Session Timeout

- Sessions may expire during long crawls
- Progress is saved automatically
- Use resume feature to continue

### Ethical Use

This tool is for:

- ✅ Educational research
- ✅ Data analysis
- ✅ Public information access
- ✅ Academic purposes

Please:

- ⚠️ Respect the website's terms of service
- ⚠️ Don't overload the servers
- ⚠️ Use reasonable delays
- ⚠️ Only collect publicly available data

## 🐛 Troubleshooting

### Issue: "ChromeDriver not found"

**Solution**: Install webdriver-manager

```bash
pip install webdriver-manager
```

### Issue: "Session timeout" or HTML responses

**Solution**:

1. Re-login in the browser when prompted
2. Use resume feature: `python crawler_selenium.py --from=XX`
3. Check progress files in the directory

### Issue: Missing data in first wilaya

**Solution**: Use the login wait feature (already implemented) or re-crawl:

```bash
python recrawl_missing.py
```

### Issue: Slow performance

**Solution**: Reduce delays in `crawler_selenium.py`:

```python
time.sleep(0.3)  # Reduce from 0.5
```

## 📝 Data Schema

### Wilayas (58 total)

01-Adrar, 02-Chlef, 03-Laghouat, ..., 58-El Meniaa

### Commune Codes

Format: `WWCC` where WW=wilaya, CC=commune
Example: `0801` = Béchar wilaya, commune 01

### School Codes

Format varies by institution

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- Add CSV export functionality
- Implement database storage
- Add data validation
- Create data visualization
- Support for other educational websites

## 📄 License

MIT License - feel free to use for educational and research purposes.

## 👨‍💻 Author

Created as a solution for collecting data from WAF-protected websites.

## 📞 Support

For issues or questions:

1. Check the troubleshooting section
2. Review existing issues on GitHub
3. Open a new issue with details

---

**Note**: This tool is provided as-is for educational purposes. Users are responsible for ensuring their use complies with applicable laws and the website's terms of service.
