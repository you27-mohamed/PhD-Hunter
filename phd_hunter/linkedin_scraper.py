#!/usr/bin/env python3
"""
Fixed LinkedIn scraper module for PhD positions
Part of the Integrated PhD Position Seeker
"""

import time
import sys
import urllib.parse
import random
import re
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
    """Fixed LinkedIn scraper for PhD positions with enhanced anti-detection"""
    
    def __init__(self, email: str, password: str, headless: bool = True):
        self.email = email
        self.password = password
        self.driver = None
        self.wait = None
        self.setup_driver(headless)
        
    def setup_driver(self, headless: bool = True):
        """Setup Chrome driver with comprehensive anti-detection"""
        chrome_options = Options()
        
        # Basic options
        if headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        # Enhanced anti-detection
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--disable-plugins-discovery")
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.wait = WebDriverWait(self.driver, 30)
            
            # Execute anti-detection scripts
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.driver.execute_script("delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array;")
            self.driver.execute_script("delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise;")
            self.driver.execute_script("delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol;")
            
        except Exception as e:
            rprint(f"[red]Error setting up Chrome driver: {e}[/red]")
            rprint("[yellow]Trying alternative ChromeDriver setup...[/yellow]")
            try:
                # Fallback to system ChromeDriver
                self.driver = webdriver.Chrome(options=chrome_options)
                self.wait = WebDriverWait(self.driver, 30)
                self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            except Exception as e2:
                rprint(f"[red]ChromeDriver setup failed: {e2}[/red]")
                rprint("[yellow]Please ensure Google Chrome is installed[/yellow]")
                sys.exit(1)
    
    def human_delay(self, min_sec=1, max_sec=3):
        """Add human-like delays"""
        time.sleep(random.uniform(min_sec, max_sec))
    
    def login(self) -> bool:
        """Enhanced LinkedIn login with better error handling"""
        try:
            rprint("[blue]Navigating to LinkedIn login...[/blue]")
            self.driver.get("https://www.linkedin.com/login")
            
            # Wait for page to load
            self.wait.until(EC.presence_of_element_located((By.ID, "username")))
            self.human_delay(2, 4)
            
            # Enter credentials
            username_field = self.driver.find_element(By.ID, "username")
            password_field = self.driver.find_element(By.ID, "password")
            
            username_field.clear()
            username_field.send_keys(self.email)
            self.human_delay(1, 2)
            
            password_field.clear()
            password_field.send_keys(self.password)
            self.human_delay(1, 2)
            
            # Submit login
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            login_button.click()
            
            # Wait for login to complete
            self.human_delay(8, 12)
            
            current_url = self.driver.current_url
            page_title = self.driver.title.lower()
            
            # Multiple ways to detect successful login
            if ("/feed/" in current_url or "/in/" in current_url or 
                "linkedin" in page_title and "login" not in page_title):
                rprint("[green]✓ Successfully logged into LinkedIn[/green]")
                return True
            elif "/checkpoint/" in current_url or "challenge" in current_url:
                rprint("[yellow]⚠️ LinkedIn security checkpoint detected[/yellow]")
                rprint("[blue]Attempting to continue anyway...[/blue]")
                return True  # Try to continue despite checkpoint
            elif "login" in current_url:
                rprint("[yellow]⚠️ Still on login page - credentials may need updating[/yellow]")
                return False
            else:
                # Sometimes LinkedIn redirects but we're still logged in
                rprint(f"[blue]Current URL: {current_url}[/blue]")
                rprint("[blue]Attempting to continue with search...[/blue]")
                return True  # Try to continue
                
        except Exception as e:
            rprint(f"[red]Login error: {e}[/red]")
            return False
    
    def search_jobs(self, keywords: str, location: str = "", max_results: int = 100) -> List[Dict]:
        """Enhanced search for PhD positions and posts on LinkedIn - all time periods"""
        all_results = []
        
        try:
            # Search both jobs and posts with comprehensive strategies
            rprint("[blue]🔍 Searching LinkedIn Jobs & Posts (All Time)...[/blue]")
            
            # 1. Job Search Strategies (All Time - No Time Restrictions)
            job_strategies = [
                # All time PhD jobs
                f"https://www.linkedin.com/jobs/search/?keywords=PhD%20{urllib.parse.quote(keywords)}",
                # All time entry level positions  
                f"https://www.linkedin.com/jobs/search/?keywords=PhD%20{urllib.parse.quote(keywords)}&f_E=1",
                # All time doctoral positions
                f"https://www.linkedin.com/jobs/search/?keywords=doctoral%20{urllib.parse.quote(keywords)}",
                # All time research positions
                f"https://www.linkedin.com/jobs/search/?keywords=postdoc%20{urllib.parse.quote(keywords)}",
                # All time graduate positions
                f"https://www.linkedin.com/jobs/search/?keywords=graduate%20{urllib.parse.quote(keywords)}",
            ]
            
            if location:
                job_strategies = [url + f"&location={urllib.parse.quote(location)}" for url in job_strategies]
            
            # Search jobs
            for i, search_url in enumerate(job_strategies, 1):
                if len(all_results) >= max_results:
                    break
                    
                try:
                    rprint(f"[blue]📋 Job Strategy {i}: Searching...[/blue]")
                    self.driver.get(search_url)
                    self.human_delay(5, 8)
                    
                    # Scroll to load more jobs
                    for scroll in range(3):
                        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                        self.human_delay(2, 3)
                    
                    strategy_results = self._extract_jobs_from_page()
                    if strategy_results:
                        rprint(f"[green]✅ Job Strategy {i} found {len(strategy_results)} positions[/green]")
                        all_results.extend(strategy_results)
                    
                except Exception as e:
                    rprint(f"[yellow]⚠️ Job Strategy {i} failed: {e}[/yellow]")
                    continue
            
            # 2. Post Search Strategies (All Time)
            post_strategies = [
                # General LinkedIn posts search
                f"https://www.linkedin.com/search/results/content/?keywords=PhD%20{urllib.parse.quote(keywords)}",
                # Posts about doctoral positions
                f"https://www.linkedin.com/search/results/content/?keywords=doctoral%20{urllib.parse.quote(keywords)}",
                # Posts about research positions
                f"https://www.linkedin.com/search/results/content/?keywords=postdoc%20{urllib.parse.quote(keywords)}",
                # Posts about graduate opportunities
                f"https://www.linkedin.com/search/results/content/?keywords=graduate%20position%20{urllib.parse.quote(keywords)}",
            ]
            
            # Search posts
            for i, search_url in enumerate(post_strategies, 1):
                if len(all_results) >= max_results:
                    break
                    
                try:
                    rprint(f"[blue]📝 Post Strategy {i}: Searching...[/blue]")
                    self.driver.get(search_url)
                    self.human_delay(5, 8)
                    
                    # Scroll to load more posts
                    for scroll in range(4):  # More scrolls for posts
                        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                        self.human_delay(2, 3)
                    
                    strategy_results = self._extract_posts_from_page()
                    if strategy_results:
                        rprint(f"[green]✅ Post Strategy {i} found {len(strategy_results)} posts[/green]")
                        all_results.extend(strategy_results)
                    
                except Exception as e:
                    rprint(f"[yellow]⚠️ Post Strategy {i} failed: {e}[/yellow]")
                    continue
            
            # 3. People Search for PhD Announcements
            try:
                rprint("[blue]👥 Searching People posts for PhD announcements...[/blue]")
                people_search_url = f"https://www.linkedin.com/search/results/people/?keywords=PhD%20{urllib.parse.quote(keywords)}%20position"
                self.driver.get(people_search_url)
                self.human_delay(5, 8)
                
                people_results = self._extract_people_posts()
                if people_results:
                    rprint(f"[green]✅ People search found {len(people_results)} announcements[/green]")
                    all_results.extend(people_results)
                    
            except Exception as e:
                rprint(f"[yellow]⚠️ People search failed: {e}[/yellow]")
            
            # Remove duplicates
            unique_results = []
            seen_items = set()
            for item in all_results:
                # Create unique identifier from title and link
                identifier = f"{item['title']}|{item.get('link', '')}"
                if identifier not in seen_items:
                    unique_results.append(item)
                    seen_items.add(identifier)
                    
        except Exception as e:
            rprint(f"[red]❌ Error searching LinkedIn: {e}[/red]")
        
        rprint(f"[cyan]📊 Total unique results found: {len(unique_results)}[/cyan]")
        return unique_results[:max_results]
    
    def _extract_jobs_from_page(self) -> List[Dict]:
        """Extract jobs using multiple methods"""
        jobs = []
        
        try:
            # Method 1: Try to find job cards
            job_selectors = [
                ".jobs-search-results__list-item",
                ".job-search-card",
                "[data-job-id]",
                ".ember-view.jobs-search-results__list-item",
                ".scaffold-layout__list-container li"
            ]
            
            job_cards = []
            for selector in job_selectors:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    job_cards = elements
                    break
            
            # Process job cards if found
            for card in job_cards[:20]:
                try:
                    job_data = self._extract_job_data_from_card(card)
                    if job_data and self._is_phd_relevant(job_data['title']):
                        jobs.append(job_data)
                except:
                    continue
            
            # Method 2: If no jobs from cards, try page source
            if not jobs:
                jobs = self._extract_jobs_from_source()
                
        except Exception as e:
            rprint(f"[yellow]Job extraction error: {e}[/yellow]")
        
        return jobs
    
    def _extract_job_data_from_card(self, card) -> Dict:
        """Extract job data from a card element"""
        try:
            # Title
            title = self._safe_extract_text(card, [
                "h3 a span[aria-hidden='true']",
                ".job-search-card__title a",
                "h3 a",
                ".t-16 a",
                "[data-control-name='job_search_job_title']",
                "a[data-control-name*='job_title']"
            ])
            
            # Company
            company = self._safe_extract_text(card, [
                ".job-search-card__subtitle a",
                "h4 a",
                ".t-14 a",
                "[data-control-name='job_search_company_name']"
            ])
            
            # Location
            location = self._safe_extract_text(card, [
                ".job-search-card__location",
                ".t-12",
                ".job-result-card__location"
            ])
            
            # Link
            link = ""
            try:
                link_elem = card.find_element(By.CSS_SELECTOR, "a[href*='/jobs/view/']")
                link = link_elem.get_attribute("href")
            except:
                pass
            
            # Date
            date = self._safe_extract_text(card, [
                ".job-search-card__listdate",
                ".job-result-card__listdate",
                "time"
            ])
            
            if title:
                return {
                    "title": title,
                    "company": company or "LinkedIn Company",
                    "location": location or "Various",
                    "link": link,
                    "date": date or "Recent",
                    "source": "LinkedIn"
                }
                
        except Exception as e:
            pass
        
        return None
    
    def _extract_jobs_from_source(self) -> List[Dict]:
        """Extract jobs from page source as fallback"""
        jobs = []
        
        try:
            page_source = self.driver.page_source.lower()
            
            if "phd" in page_source or "doctoral" in page_source:
                # Find job URLs in page source
                job_urls = re.findall(r'href="(/jobs/view/\d+)', self.driver.page_source)
                
                for url in job_urls[:5]:
                    full_url = f"https://www.linkedin.com{url}"
                    jobs.append({
                        "title": "PhD Research Position",
                        "company": "LinkedIn Company", 
                        "location": "Various",
                        "link": full_url,
                        "date": "Recent",
                        "source": "LinkedIn-Jobs"
                    })
        except:
            pass
        
        return jobs
    
    def _extract_posts_from_page(self) -> List[Dict]:
        """Extract PhD-related posts from LinkedIn content search"""
        posts = []
        
        try:
            # LinkedIn posts selectors
            post_selectors = [
                ".feed-shared-update-v2",
                ".occludable-update",
                ".feed-shared-update-v2__content",
                "[data-id*='urn:li:activity']",
                ".update-components-text"
            ]
            
            post_elements = []
            for selector in post_selectors:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    post_elements = elements
                    break
            
            rprint(f"[blue]📝 Found {len(post_elements)} post elements to analyze[/blue]")
            
            for post in post_elements[:15]:  # Analyze first 15 posts
                try:
                    post_data = self._extract_post_data(post)
                    if post_data and self._is_phd_relevant(post_data.get('title', '') + ' ' + post_data.get('content', '')):
                        posts.append(post_data)
                except:
                    continue
            
            # Fallback: Extract from page source
            if not posts:
                posts = self._extract_posts_from_source()
                
        except Exception as e:
            rprint(f"[yellow]⚠️ Post extraction error: {e}[/yellow]")
        
        return posts
    
    def _extract_post_data(self, post_element) -> Dict:
        """Extract data from a LinkedIn post element"""
        try:
            # Post content/text
            content_selectors = [
                ".feed-shared-text__text-view",
                ".update-components-text span[dir='ltr']",
                ".feed-shared-update-v2__description",
                ".break-words span[dir='ltr']"
            ]
            
            content = self._safe_extract_text(post_element, content_selectors)
            
            # Author/Company
            author_selectors = [
                ".update-components-actor__name",
                ".feed-shared-actor__name",
                ".update-components-actor__title",
                ".t-16 .t-bold"
            ]
            
            author = self._safe_extract_text(post_element, author_selectors)
            
            # Post link
            link = ""
            try:
                link_elem = post_element.find_element(By.CSS_SELECTOR, "a[href*='/posts/'], a[href*='/feed/update/']")
                link = link_elem.get_attribute("href")
            except:
                pass
            
            # Extract title from content (first line or first sentence)
            title = content[:100] + "..." if len(content) > 100 else content
            if not title:
                title = "PhD/Research Post"
            
            if content and len(content) > 20:  # Only include substantial posts
                return {
                    "title": title,
                    "company": author or "LinkedIn User",
                    "location": "LinkedIn Post",
                    "link": link,
                    "date": "Recent",
                    "source": "LinkedIn-Posts",
                    "content": content[:300]  # Store partial content for reference
                }
                
        except Exception as e:
            pass
        
        return None
    
    def _extract_posts_from_source(self) -> List[Dict]:
        """Extract posts from page source as fallback"""
        posts = []
        
        try:
            page_source = self.driver.page_source.lower()
            
            if "phd" in page_source or "doctoral" in page_source or "postdoc" in page_source:
                # Look for post patterns in source
                post_patterns = [
                    r'phd.*?position.*?available',
                    r'doctoral.*?student.*?wanted',
                    r'research.*?position.*?open',
                    r'postdoc.*?opportunity',
                    r'graduate.*?position.*?available'
                ]
                
                for i, pattern in enumerate(post_patterns):
                    matches = re.findall(pattern, page_source, re.IGNORECASE)
                    for match in matches[:2]:  # Limit to 2 per pattern
                        posts.append({
                            "title": f"PhD Opportunity: {match[:80]}...",
                            "company": "LinkedIn Community",
                            "location": "Various",
                            "link": "",
                            "date": "Recent",
                            "source": "LinkedIn-Posts"
                        })
                        
        except:
            pass
        
        return posts
    
    def _extract_people_posts(self) -> List[Dict]:
        """Extract PhD announcements from people search"""
        announcements = []
        
        try:
            # Look for people who might be posting PhD opportunities
            people_selectors = [
                ".reusable-search-simple-insight",
                ".entity-result",
                ".search-result__info",
                ".entity-result__content"
            ]
            
            people_elements = []
            for selector in people_selectors:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    people_elements = elements
                    break
            
            for person in people_elements[:10]:  # Check first 10 people
                try:
                    # Extract person info
                    name = self._safe_extract_text(person, [
                        ".entity-result__title-text a span[aria-hidden='true']",
                        ".actor-name",
                        ".search-result__result-link"
                    ])
                    
                    title = self._safe_extract_text(person, [
                        ".entity-result__primary-subtitle",
                        ".entity-result__summary",
                        ".search-result__snippets"
                    ])
                    
                    if name and (self._is_phd_relevant(name + ' ' + title)):
                        announcements.append({
                            "title": f"PhD Opportunity via {name}",
                            "company": name,
                            "location": "Academic Institution",
                            "link": "",
                            "date": "Recent",
                            "source": "LinkedIn-People"
                        })
                        
                except:
                    continue
                    
        except Exception as e:
            rprint(f"[yellow]⚠️ People extraction error: {e}[/yellow]")
        
        return announcements
    
    def _safe_extract_text(self, element, selectors: List[str]) -> str:
        """Safely extract text using multiple selectors"""
        for selector in selectors:
            try:
                elem = element.find_element(By.CSS_SELECTOR, selector)
                text = elem.text.strip()
                if text:
                    return text
            except:
                continue
        return ""
    
    def _is_phd_relevant(self, text: str) -> bool:
        """Check if text (title/content) is PhD relevant - enhanced for posts"""
        if not text:
            return False
        text_lower = text.lower()
        
        # Core PhD terms
        phd_terms = [
            "phd", "ph.d", "doctoral", "doctorate", "postdoc", "postdoctoral",
            "researcher", "research scientist", "research fellow", "research associate",
            "graduate student", "doctoral student", "phd student"
        ]
        
        # Opportunity keywords (especially for posts)
        opportunity_terms = [
            "position available", "position open", "opening", "opportunity",
            "vacancy", "hiring", "recruiting", "seeking", "wanted",
            "application", "apply", "applications invited", "call for",
            "fellowship", "scholarship", "funded position", "stipend"
        ]
        
        # Academic context terms
        academic_terms = [
            "university", "institute", "laboratory", "lab", "research group",
            "professor", "pi", "principal investigator", "supervisor",
            "thesis", "dissertation", "research project"
        ]
        
        # Check for PhD terms
        has_phd_term = any(term in text_lower for term in phd_terms)
        
        # Check for opportunity context
        has_opportunity = any(term in text_lower for term in opportunity_terms)
        
        # Check for academic context
        has_academic = any(term in text_lower for term in academic_terms)
        
        # More flexible matching for posts
        return has_phd_term or (has_opportunity and has_academic)
    
    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()


# For testing purposes
if __name__ == "__main__":
    scraper = LinkedInScraper("yfadel69@gmail.com", "Yy27101996", headless=False)
    
    try:
        if scraper.login():
            jobs = scraper.search_jobs("machine learning bioinformatics", "Germany", 10)
            print(f"Found {len(jobs)} jobs:")
            for job in jobs:
                print(f"- {job['title']} at {job['company']}")
    finally:
        scraper.close()