#Coded by Who Knows @Moonlightcrow
#Telegram: https://t.me/Moonlightcrow
# pip install aiohttp colorama

import asyncio
import aiohttp
import random
import urllib.parse
import sys
import json
from typing import List, Dict, Any
from colorama import Fore, Style , init


green = Fore.GREEN
red = Fore.RED
cyan = Fore.CYAN
init(autoreset=True)
class DomainChecker:
    def __init__(self, 
                input_file: str | None = None,
                output_file: str| None = None) -> None:
        self.input_file = input_file 
        self.output_file = output_file
        self.api_url = "https://www.trustpositif.web.id/api/check-wso"
        self.batch_size = 20
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:128.0) Gecko/20100101 Firefox/128.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/143.0.0.0"
        ]

    async def extract_domain(self, 
                       url: str | None = None) -> str:
        """remove everything after the 3rd slash."""

        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url
        
        parsed_url = urllib.parse.urlparse(url)
        return f"{parsed_url.scheme}://{parsed_url.netloc}"
    
    async def read_file(self) -> List[str]:
        """read input text file."""
        try:
            with open(self.input_file, 'r' , encoding='utf-8') as f:
                urls = [line.strip() for line in f if line.strip()]
            return urls
        except FileNotFoundError:
            print(f"Error:'{self.input_file}' file not found.")
            return []
        
    async def fetch_data(self, session : aiohttp.ClientSession, domains: List[str]) -> List[Dict[str, Any]]:
        """send request."""
        headers = {
            "Host": "www.trustpositif.web.id",
            "Content-Type": "application/json",
            "User-Agent": random.choice(self.user_agents),
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.9",
            "Origin": "https://www.trustpositif.web.id",
            "Referer": "https://www.trustpositif.web.id/",
            "Sec-Fetch-Site": "same-origin",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Dest": "empty"
        }

        payload = {"domains": domains}
        
        results = []
        try:
            async with session.post(self.api_url, headers=headers, json=payload) as response:
                if response.status == 200:
                    data = await response.json()
                    for domain in domains:
                        domain_data = data.get(domain, {})
                        if domain_data:
                            result = {
                                "domain": domain,
                                "da": domain_data.get("da"),
                                "pa": domain_data.get("pa"),
                                "spam_score": domain_data.get("spam_score"),
                                "total_backlinks": domain_data.get("total_backlinks")
                            }
                            print(f'{green}[+]{Style.RESET_ALL} Processed: {cyan}{domain}{Style.RESET_ALL} | DA: {green}{result["da"]}{Style.RESET_ALL} | PA: {green}{result["pa"]}{Style.RESET_ALL} | Spam Score: {red}{result["spam_score"]}{Style.RESET_ALL} | Backlinks: {cyan}{result["total_backlinks"]}{Style.RESET_ALL}')
                        else:
                            result = {"domain": domain, "error": "No data found"}
                        results.append(result)                   
        
        except aiohttp.ClientError:
            for domain in domains:
                results.append({"domain": domain, "error": "network Error"})
        except Exception:
            for domain in domains:
                results.append({"domain": domain, "error": "unexpected error"})
        return results
    
    async def save_results(self, all_results: List[Dict[str, Any]]) -> None:
        """save results."""
        with open(self.output_file, 'w', encoding='utf-8') as f:
            for result in all_results:
                original_url = result.get('original_url', 'N/A')
                output_data = {
                        "da": result.get("da"),
                        "pa": result.get("pa"),
                        "spam_score": result.get("spam_score"),
                        "total_backlinks": result.get("total_backlinks")
                    }
                
                f.write(f"{original_url} {json.dumps(output_data)}\n")
    
    async def run(self) -> None:
        """main workflow."""
        urls = await self.read_file()    
        print(f"Processing {green}{len(urls)}{Style.RESET_ALL} URLs...")        
        domains = []
        url_to_domain = {}
        for url in urls:
            domain = await self.extract_domain(url)
            if domain:
                domains.append(domain)
                url_to_domain[domain] = url
        
        all_results = []
        async with aiohttp.ClientSession() as session:
            for i in range(0, len(domains), self.batch_size):
                batch = domains[i:i + self.batch_size]
                results = await self.fetch_data(session, batch)

                for result in results:
                    result['original_url'] = url_to_domain.get(result.get('domain', ''), 'N/A')
                    all_results.append(result)

        await self.save_results(all_results)
        print(f"Results saved to '{cyan}{self.output_file}{Style.RESET_ALL}'")

async def main() -> None:
    checker = DomainChecker(input("[+] Enter the path to your input file: ").strip(), "da-pa-results.txt")
    await checker.run()
        

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nExiting.")
        sys.exit()