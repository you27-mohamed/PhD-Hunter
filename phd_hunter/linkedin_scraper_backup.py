#!/usr/bin/env python3
"""
LinkedIn scraper module for PhD positions
Part of the Integrated PhD Position Seeker
"""

import time
import sys
import urllib.parse
from typing import List, Dict
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from rich import print as rprint


class LinkedInScraper:
    """Enhanced LinkedIn scraper for PhD positions"""
    
    def __init__(self, email: str, password: str, headless: bool = True):
        self.email = email
        self.password = password
        self.driver = None
        self.setup_driver(headless)
        
    def setup_driver(self, headless: bool = True):
        """Setup Chrome driver with comprehensive options"""
        chrome_options = Options()
        
        # Basic options
        if headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        # Anti-detection options
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        try:
            # Use webdriver-manager to automatically handle ChromeDriver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            # Execute script to hide webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        except Exception as e:
            rprint(f"[red]Error setting up Chrome driver: {e}[/red]")
            rprint("[yellow]Trying alternative ChromeDriver setup...[/yellow]")
            try:
                # Fallback to system ChromeDriver
                self.driver = webdriver.Chrome(options=chrome_options)
                self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            except Exception as e2:
                rprint(f"[red]ChromeDriver setup failed: {e2}[/red]")
                rprint("[yellow]Please ensure Google Chrome is installed[/yellow]")
                sys.exit(1)
    
    def login(self) -> bool:
        """Enhanced LinkedIn login with better error handling"""
        try:
            rprint("[blue]Navigating to LinkedIn login...[/blue]")
            self.driver.get("https://www.linkedin.com/login")
            
            # Wait for page to load
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            
            # Enter credentials
            email_elem = self.driver.find_element(By.ID, "username")
            email_elem.clear()
            email_elem.send_keys(self.email)
            
            password_elem = self.driver.find_element(By.ID, "password")
            password_elem.clear()
            password_elem.send_keys(self.password)
            
            # Submit form
            password_elem.submit()
            
            # Wait for navigation
            time.sleep(5)
            
            # Check for successful login indicators
            current_url = self.driver.current_url
            if any(indicator in current_url for indicator in ["feed", "mynetwork", "jobs", "people"]):
                rprint("[green]✓ Successfully logged into LinkedIn[/green]")
                return True
            elif "challenge" in current_url:
                rprint("[yellow]LinkedIn security challenge detected. Please complete manually.[/yellow]")
                input("Press Enter after completing the challenge...")
                return True
            else:
                rprint(f"[red]Login may have failed. Current URL: {current_url}[/red]")
                return False
                
        except Exception as e:
            rprint(f"[red]Login error: {e}[/red]")
            return False
    
    def search_jobs(self, keywords: str, location: str = "", max_results: int = 100) -> List[Dict]:
        """Search for PhD positions on LinkedIn"""
        jobs = []
        
        try:
            # Build search URL directly (bypass search box interaction)
            search_terms = f"PhD {keywords}"
            search_url = f"https://www.linkedin.com/jobs/search/?keywords={urllib.parse.quote(search_terms)}&f_TPR=r86400"  # Past 24 hours
            
            if location:
                search_url += f"&location={urllib.parse.quote(location)}"
            
            rprint(f"[blue]Searching LinkedIn for: {search_terms}[/blue]")
            rprint(f"[blue]Using direct URL: {search_url}[/blue]")
            
            # Set page load timeout to avoid hanging
            self.driver.set_page_load_timeout(45)
            self.driver.get(search_url)
            time.sleep(5)  # Increased wait time
            
            # Scroll to load more jobs
            for i in range(5):  # Scroll 5 times
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
            
            # Find all job cards
            job_cards = self.driver.find_elements(By.CSS_SELECTOR, ".job-search-card, .jobs-search-results__list-item")
            
            rprint(f"[blue]Found {len(job_cards)} job cards to process[/blue]")
            
            for i, card in enumerate(job_cards[:max_results]):
                try:
                    # Extract job information with multiple selectors
                    title = self._safe_extract_text(card, [
                        ".base-search-card__title a",
                        ".job-search-card__title a", 
                        "h3 a",
                        ".jobs-unified-top-card__job-title a"
                    ])
                    
                    company = self._safe_extract_text(card, [
                        ".base-search-card__subtitle a",
                        ".job-search-card__subtitle-link",
                        "h4 a",
                        ".jobs-unified-top-card__company-name a"
                    ])
                    
                    location = self._safe_extract_text(card, [
                        ".job-search-card__location",
                        ".jobs-unified-top-card__bullet",
                        ".job-result-card__location"
                    ])
                    
                    # Get job link
                    link_elem = card.find_element(By.CSS_SELECTOR, "a[href*='/jobs/view/']")
                    link = link_elem.get_attribute("href") if link_elem else ""
                    
                    # Try to get date posted
                    date_posted = self._safe_extract_text(card, [
                        ".job-search-card__listdate",
                        ".job-result-card__listdate",
                        "time"
                    ])
                    
                    if title and any(term in title.lower() for term in ["phd", "ph.d", "doctoral", "doctorate", "postdoc"]):
                        job_info = {
                            "title": title,
                            "company": company or "Unknown",
                            "location": location or "Unknown",
                            "link": link,
                            "date": date_posted or "Recent",
                            "source": "LinkedIn"
                        }
                        jobs.append(job_info)
                        rprint(f"[green]Found PhD position: {title[:50]}...[/green]")
                        
                except Exception as e:
                    continue  # Skip problematic cards
            
            # Try additional search terms
            additional_terms = ["doctoral researcher", "PhD student", "research position"]
            for term in additional_terms:
                if len(jobs) < max_results:
                    additional_jobs = self._search_specific_term(term, location, max_results - len(jobs))
                    jobs.extend(additional_jobs)
                    
        except Exception as e:
            rprint(f"[red]Error searching LinkedIn: {e}[/red]")
        
        return jobs
    
    def _safe_extract_text(self, element, selectors: List[str]) -> str:
        """Safely extract text using multiple selectors"""
        for selector in selectors:
            try:
                elem = element.find_element(By.CSS_SELECTOR, selector)
                return elem.text.strip()
            except:
                continue
        return ""
    
    def _search_specific_term(self, term: str, location: str, max_results: int) -> List[Dict]:
        """Search for a specific term"""
        try:
            search_url = f"https://www.linkedin.com/jobs/search/?keywords={urllib.parse.quote(term)}"
            if location:
                search_url += f"&location={urllib.parse.quote(location)}"
            
            self.driver.get(search_url)
            time.sleep(2)
            
            jobs = []
            job_cards = self.driver.find_elements(By.CSS_SELECTOR, ".job-search-card")[:max_results]
            
            for card in job_cards:
                try:
                    title = self._safe_extract_text(card, [".base-search-card__title a"])
                    if any(phd_term in title.lower() for phd_term in ["phd", "doctoral", "postdoc"]):
                        company = self._safe_extract_text(card, [".base-search-card__subtitle a"])
                        location_text = self._safe_extract_text(card, [".job-search-card__location"])
                        
                        link_elem = card.find_element(By.CSS_SELECTOR, "a[href*='/jobs/view/']")
                        link = link_elem.get_attribute("href") if link_elem else ""
                        
                        jobs.append({
                            "title": title,
                            "company": company,
                            "location": location_text,
                            "link": link,
                            "date": "Recent",
                            "source": "LinkedIn"
                        })
                except:
                    continue
                    
            return jobs
        except:
            return []
    
    def close(self):
        """Close the driver"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass