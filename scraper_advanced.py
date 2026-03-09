#!/usr/bin/env python3
"""
HR Email Scraper - Advanced Version
S Playwright stealth mode i proxy/Tor podrškom
"""

import argparse
import csv
import json
import random
import re
import time
from datetime import datetime
from typing import List, Dict, Optional

try:
    from playwright.sync_api import sync_playwright, Page
    from playwright_stealth import stealth_sync
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("⚠️  Playwright nije instaliran. Instaliraj: pip install playwright playwright-stealth")

import requests
from bs4 import BeautifulSoup
from tqdm import tqdm


class AdvancedEmailScraper:
    def __init__(self, use_proxy: bool = False, use_tor: bool = False, headless: bool = True, delay: tuple = (3, 6)):
        self.use_proxy = use_proxy
        self.use_tor = use_tor
        self.headless = headless
        self.delay = delay  # (min, max) seconds
        self.collected_emails = []
        self.proxies = []
        
        if use_proxy:
            self.load_free_proxies()
        
    def load_free_proxies(self):
        """Učitava listu besplatnih proxyja"""
        try:
            # Free proxy API
            response = requests.get('https://api.proxyscrape.com/v2/?request=displayproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all', timeout=10)
            self.proxies = [p.strip() for p in response.text.strip().split('\n') if p.strip()]
            print(f"✅ Učitano {len(self.proxies)} besplatnih proxyja")
        except Exception as e:
            print(f"⚠️  Ne mogu učitati proxyje: {e}")
            self.proxies = []
    
    def get_random_proxy(self) -> Optional[Dict[str, str]]:
        """Vraća random proxy"""
        if not self.proxies:
            return None
        proxy = random.choice(self.proxies)
        return {'http': f'http://{proxy}', 'https': f'http://{proxy}'}
    
    def human_delay(self):
        """Simulira ljudsko kašnjenje"""
        time.sleep(random.uniform(self.delay[0], self.delay[1]))
    
    def random_mouse_move(self, page: Page):
        """Simulira slučajne mouse pokrete"""
        try:
            for _ in range(random.randint(2, 5)):
                x = random.randint(100, 800)
                y = random.randint(100, 600)
                page.mouse.move(x, y)
                time.sleep(random.uniform(0.1, 0.3))
        except:
            pass
    
    def random_scroll(self, page: Page):
        """Simulira scrollanje"""
        try:
            scroll_amount = random.randint(300, 800)
            page.evaluate(f'window.scrollBy(0, {scroll_amount})')
            time.sleep(random.uniform(0.5, 1.5))
        except:
            pass
    
    def search_google_playwright(self, query: str, num_results: int = 10) -> List[str]:
        """
        Pretražuje Google koristeći Playwright (stealth mode)
        """
        urls = []
        
        if not PLAYWRIGHT_AVAILABLE:
            print("❌ Playwright nije dostupan, koristim osnovnu metodu")
            return self.search_google_basic(query, num_results)
        
        with sync_playwright() as p:
            # Konfiguriraj browser
            browser_options = {
                'headless': self.headless,
            }
            
            # Dodaj proxy ako je uključen
            if self.use_tor:
                browser_options['proxy'] = {'server': 'socks5://127.0.0.1:9050'}
            elif self.use_proxy and self.proxies:
                proxy = random.choice(self.proxies)
                browser_options['proxy'] = {'server': f'http://{proxy}'}
            
            browser = p.chromium.launch(**browser_options)
            
            context = browser.new_context(
                viewport={'width': random.randint(1200, 1920), 'height': random.randint(700, 1080)},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
            
            page = context.new_page()
            
            # Aktiviraj stealth mode
            stealth_sync(page)
            
            try:
                page_num = 0
                while len(urls) < num_results and page_num < 5:
                    start = page_num * 10
                    search_url = f'https://www.google.com/search?q={query}&start={start}&num=10&gl=hr&hl=hr'
                    
                    print(f"🔍 Pretražujem stranicu {page_num + 1}...")
                    
                    page.goto(search_url, wait_until='networkidle', timeout=30000)
                    self.human_delay()
                    
                    # Simuliraj ljudsko ponašanje
                    self.random_mouse_move(page)
                    self.random_scroll(page)
                    
                    # Pričekaj da se rezultati učitaju
                    page.wait_for_selector('div.g, div[data-header-feature]', timeout=10000)
                    
                    # Ekstrahiraj URL-ove
                    results = page.query_selector_all('div.g a[href^="http"]')
                    for result in results:
                        href = result.get_attribute('href')
                        if href and 'google.com' not in href:
                            urls.append(href)
                    
                    page_num += 1
                    self.human_delay()
                    
            except Exception as e:
                print(f"⚠️  Greška: {e}")
            finally:
                browser.close()
        
        return urls[:num_results]
    
    def search_google_basic(self, query: str, num_results: int = 10) -> List[str]:
        """Osnovna Google pretraga kao fallback"""
        urls = []
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            proxies = None
            
            if self.use_proxy and self.proxies:
                proxies = self.get_random_proxy()
            elif self.use_tor:
                proxies = {'http': 'socks5://127.0.0.1:9050', 'https': 'socks5://127.0.0.1:9050'}
            
            for start in range(0, num_results, 10):
                url = f'https://www.google.com/search?q={query}&start={start}&num=10&gl=hr&hl=hr'
                response = requests.get(url, headers=headers, proxies=proxies, timeout=15)
                
                soup = BeautifulSoup(response.text, 'html.parser')
                for g in soup.find_all('div', class_='g'):
                    anchors = g.find_all('a')
                    if anchors:
                        link = anchors[0]['href']
                        if link.startswith('/url?q='):
                            link = link.split('/url?q=')[1].split('&')[0]
                        if link.startswith('http') and 'google.com' not in link:
                            urls.append(link)
                
                time.sleep(random.uniform(2, 4))
                
        except Exception as e:
            print(f"Greška: {e}")
        
        return urls[:num_results]
    
    def extract_emails_from_page(self, url: str) -> List[Dict]:
        """Ekstrahira emailove s web stranice"""
        emails = []
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            proxies = None
            
            if self.use_proxy and self.proxies:
                proxies = self.get_random_proxy()
            elif self.use_tor:
                proxies = {'http': 'socks5://127.0.0.1:9050', 'https': 'socks5://127.0.0.1:9050'}
            
            response = requests.get(url, headers=headers, proxies=proxies, timeout=15)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Ukloni script i style
            for script in soup(["script", "style"]):
                script.decompose()
            
            text = soup.get_text()
            
            # Regex za emailove
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            found_emails = re.findall(email_pattern, text)
            
            seen = set()
            for email in found_emails:
                email = email.lower()
                if email not in seen and self.is_valid_email(email):
                    seen.add(email)
                    
                    naziv = self.extract_company_name(soup, url)
                    
                    emails.append({
                        'email': email,
                        'website': url,
                        'naziv_tvrtke': naziv,
                        'timestamp': datetime.now().isoformat()
                    })
            
        except Exception as e:
            pass
        
        return emails
    
    def is_valid_email(self, email: str) -> bool:
        """Validira email"""
        invalid_patterns = [
            'example.com', 'test.com', 'domain.com', 'email.com',
            'yourname', 'noreply', 'no-reply', 'admin@localhost',
            'info@localhost', 'postmaster', 'webmaster', '.png@', '.jpg@'
        ]
        
        for pattern in invalid_patterns:
            if pattern in email.lower():
                return False
        
        if '@' not in email or len(email) < 5 or len(email) > 100:
            return False
        
        return True
    
    def extract_company_name(self, soup: BeautifulSoup, url: str) -> str:
        """Ekstrahira naziv tvrtke"""
        if soup.title:
            title = soup.title.string
            if title:
                title = re.sub(r'\s*[-|]\s*(Home|Početna|Naslovna).*', '', title, flags=re.IGNORECASE)
                return title.strip()
        
        domain = url.split('/')[2].replace('www.', '')
        return domain
    
    def search_by_industry(self, industrija: str, regija: Optional[str] = None, 
                          target_count: int = 50) -> List[Dict]:
        """Glavna metoda za pretraživanje"""
        print(f"\n{'='*60}")
        print(f"🔍 Pretražujem: {industrija}")
        if regija:
            print(f"📍 Regija: {regija}")
        print(f"🎯 Cilj: {target_count} emailova")
        print(f"🛡️  Metoda: {'Tor' if self.use_tor else 'Proxy' if self.use_proxy else 'Stealth'}")
        print(f"{'='*60}\n")
        
        query = f'{industrija} tvrtka d.o.o. Hrvatska kontakt email'
        if regija:
            query += f' {regija}'
        
        all_emails = []
        
        with tqdm(total=target_count, desc="Prikupljanje") as pbar:
            # Koristi Playwright za pretragu
            urls = self.search_google_playwright(query, num_results=target_count * 2)
            
            for url in urls:
                if len(all_emails) >= target_count:
                    break
                
                emails = self.extract_emails_from_page(url)
                
                for email_data in emails:
                    if email_data['email'] not in [e['email'] for e in all_emails]:
                        email_data['industrija'] = industrija
                        email_data['regija'] = regija or 'Hrvatska'
                        all_emails.append(email_data)
                        pbar.update(1)
                        
                        if len(all_emails) >= target_count:
                            break
                
                # Rotiraj proxy svakih 5 stranica ako je uključen
                if self.use_proxy and len(all_emails) % 5 == 0:
                    print("🔄 Rotiram proxy...")
                    time.sleep(random.uniform(5, 10))
        
        return all_emails[:target_count]
    
    def save_to_csv(self, emails: List[Dict], filename: str):
        """Spremi u CSV"""
        if not emails:
            print("❌ Nema emailova za spremiti")
            return
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['naziv_tvrtke', 'email', 'industrija', 'regija', 'website', 'timestamp'])
            writer.writeheader()
            writer.writerows(emails)
        
        print(f"\n✅ Spremljeno {len(emails)} emailova u {filename}")
    
    def save_to_json(self, emails: List[Dict], filename: str):
        """Spremi u JSON"""
        if not emails:
            print("❌ Nema emailova za spremiti")
            return
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(emails, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Spremljeno {len(emails)} emailova u {filename}")


def main():
    parser = argparse.ArgumentParser(
        description='HR Email Scraper - Advanced Version s anti-detection',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Primjeri:
  # Stealth mode (default)
  python scraper_advanced.py --industrija "it" --broj 50
  
  # S besplatnim proxyjima
  python scraper_advanced.py --industrija "gradjevina" --broj 50 --proxy-free
  
  # S Tor mrežom (najbolja zaštita)
  python scraper_advanced.py --industrija "turizam" --broj 50 --tor
  
  # Vidi što radi (nije headless)
  python scraper_advanced.py --industrija "it" --broj 10 --debug
        """
    )
    
    parser.add_argument('--industrija', '-i', required=True, help='Industrija za pretragu')
    parser.add_argument('--broj', '-n', type=int, default=50, help='Broj emailova (default: 50)')
    parser.add_argument('--regija', '-r', help='Regija (npr. "zagreb", "split")')
    parser.add_argument('--output', '-o', default='emails_advanced', help='Output filename bez ekstenzije')
    parser.add_argument('--format', '-f', choices=['csv', 'json'], default='csv', help='Format outputa')
    
    # Anti-detection opcije
    parser.add_argument('--proxy-free', action='store_true', help='Koristi besplatne proxyje')
    parser.add_argument('--tor', action='store_true', help='Koristi Tor mrežu')
    parser.add_argument('--proxy', help='Vlastiti proxy (http://user:pass@proxy:port)')
    parser.add_argument('--headless', default='true', help='Headless mode (true/false)')
    parser.add_argument('--debug', action='store_true', help='Debug mode - vidi browser')
    
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print("🇭🇷  HR EMAIL SCRAPER - ADVANCED")
    print("="*60)
    
    # Konfiguriraj scraper
    headless = args.headless.lower() != 'false' and not args.debug
    
    scraper = AdvancedEmailScraper(
        use_proxy=args.proxy_free,
        use_tor=args.tor,
        headless=headless,
        delay=(3, 7) if args.tor else (2, 5)
    )
    
    # Pokreni pretragu
    emails = scraper.search_by_industry(
        industrija=args.industrija,
        regija=args.regija,
        target_count=args.broj
    )
    
    # Spremi rezultate
    output_file = f"{args.output}.{args.format}"
    if args.format == 'csv':
        scraper.save_to_csv(emails, output_file)
    else:
        scraper.save_to_json(emails, output_file)
    
    # Ispiši statistiku
    print("\n📊 STATISTIKA:")
    print(f"   Pronađeno emailova: {len(emails)}")
    print(f"   Industrija: {args.industrija}")
    if args.regija:
        print(f"   Regija: {args.regija}")
    print(f"   Metoda: {'Tor' if args.tor else 'Proxy' if args.proxy_free else 'Stealth'}")
    print(f"   Output: {output_file}")


if __name__ == '__main__':
    main()
