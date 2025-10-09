#!/usr/bin/env python3
"""
Academic scraper module for PhD positions
Scrapes scholarshipdb.net and findaphd.com
Part of the Integrated PhD Position Seeker
"""

import asyncio
from typing import List, Dict
import httpx
from bs4 import BeautifulSoup as bs
from rich import print as rprint


class AcademicScraper:
    """Scraper for academic sources"""
    
    SOURCES = {
        "scholarshipdb": {
            "query": "https://scholarshipdb.net/scholarships/Program-PhD?page={page}&q={fields}",
            "selectors": {
                "title": "h4 a",
                "country": ".list-unstyled a.text-success",
                "date": ".list-unstyled span.text-muted",
                "link": ".list-unstyled h4 a"
            },
            "base_url": "https://scholarshipdb.net"
        },
        "findaphd": {
            "query": "https://www.findaphd.com/phds/?Keywords={fields}&PG={page}",
            "selectors": {
                "title": ".phd-result__details h4 a",
                "country": ".country-flag",
                "date": ".phd-result__details .small",
                "link": ".phd-result__details h4 a"
            },
            "base_url": "https://www.findaphd.com"
        }
    }
    
    async def scrape_source(self, source: str, keywords: str, max_pages: int = 5) -> List[Dict]:
        """Scrape a specific academic source"""
        positions = []
        
        if source not in self.SOURCES:
            return positions
        
        config = self.SOURCES[source]
        fields = "%20".join([f'"{kw.strip()}"' for kw in keywords.split(",")])
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            for page in range(1, max_pages + 1):
                try:
                    url = config["query"].format(fields=fields, page=page)
                    response = await client.get(url, headers=headers)
                    
                    if response.status_code != 200:
                        continue
                    
                    soup = bs(response.text, "html.parser")
                    
                    # Extract positions
                    titles = soup.select(config["selectors"]["title"])
                    countries = soup.select(config["selectors"]["country"])
                    dates = soup.select(config["selectors"]["date"])
                    links = soup.select(config["selectors"]["link"])
                    
                    for i, title in enumerate(titles):
                        try:
                            country = countries[i].text.strip() if i < len(countries) else ""
                            if source == "findaphd" and countries[i].get("title"):
                                country = countries[i]["title"]
                            
                            date_text = dates[i].text.strip() if i < len(dates) else ""
                            link_href = links[i].get("href", "") if i < len(links) else ""
                            
                            # Make absolute URL
                            if link_href and not link_href.startswith("http"):
                                link_href = config["base_url"] + link_href
                            
                            positions.append({
                                "title": title.text.strip(),
                                "country": country,
                                "date": date_text,
                                "link": link_href,
                                "source": source
                            })
                            
                        except Exception:
                            continue
                    
                    # Small delay between pages
                    await asyncio.sleep(1)
                    
                except Exception as e:
                    rprint(f"[yellow]Error scraping page {page} from {source}: {e}[/yellow]")
                    continue
        
        return positions
    
    async def scrape_all_sources(self, keywords: str, max_pages: int = 5) -> List[Dict]:
        """Scrape all academic sources concurrently"""
        tasks = []
        for source in self.SOURCES.keys():
            task = asyncio.create_task(self.scrape_source(source, keywords, max_pages))
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        all_positions = []
        for result in results:
            if isinstance(result, list):
                all_positions.extend(result)
            elif isinstance(result, Exception):
                rprint(f"[yellow]Academic scraping error: {result}[/yellow]")
        
        return all_positions