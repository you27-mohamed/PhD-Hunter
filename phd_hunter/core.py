#!/usr/bin/env python3
"""
Core integration module for PhD Position Seeker
Combines LinkedIn and academic sources with rich CLI interface
"""

import asyncio
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import pandas as pd
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.prompt import Confirm
from rich import print as rprint

from .linkedin_scraper import LinkedInScraper
from .academic_scraper import AcademicScraper

console = Console()


class PhDHunter:
    """Main class that integrates all sources"""
    
    def __init__(self, keywords: str, linkedin_email: str = "", linkedin_password: str = "", 
                 max_pages: int = 5, countries: str = "", use_linkedin: bool = True):
        self.keywords = keywords
        self.linkedin_email = linkedin_email
        self.linkedin_password = linkedin_password
        self.max_pages = max_pages
        self.desired_countries = [c.strip().lower() for c in countries.split(",") if c.strip()]
        self.countries = self.desired_countries  # Alias for compatibility
        self.use_linkedin = use_linkedin and linkedin_email and linkedin_password
        
        # Process keywords for URL encoding
        self.fields = "%20".join([f'%22{kw.strip().replace(" ", "%20")}%22' for kw in keywords.split(",")])
        
        self.all_positions = []
        
    def filter_by_country(self, positions: List[Dict]) -> List[Dict]:
        """Filter positions by desired countries"""
        if not self.desired_countries:
            return positions
        
        filtered = []
        for pos in positions:
            country = pos.get("country", "").lower()
            if any(desired in country for desired in self.desired_countries):
                filtered.append(pos)
        
        return filtered
    
    async def run_search(self) -> pd.DataFrame:
        """Run comprehensive search across all sources"""
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console,
        ) as progress:
            
            # Create tasks
            tasks = []
            
            # Academic sources
            academic_task = progress.add_task("[cyan]Academic Sources", total=2)
            scraper = AcademicScraper()
            
            for source in ["scholarshipdb", "findaphd"]:
                task = asyncio.create_task(
                    scraper.scrape_source(source, self.keywords, self.max_pages)
                )
                tasks.append((task, source))
            
            # LinkedIn task
            linkedin_task = None
            if self.use_linkedin:
                linkedin_task = progress.add_task("[blue]LinkedIn", total=1)
            
            # Execute academic scraping
            academic_results = []
            for task, source in tasks:
                try:
                    positions = await task
                    academic_results.extend(positions)
                    progress.update(academic_task, advance=1)
                    rprint(f"[green]✓ Scraped {len(positions)} positions from {source}[/green]")
                except Exception as e:
                    rprint(f"[red]Error scraping {source}: {e}[/red]")
                    progress.update(academic_task, advance=1)
            
            # Filter academic results
            academic_results = self.filter_by_country(academic_results)
            self.all_positions.extend(academic_results)
            
            # LinkedIn scraping with improved error handling
            if self.use_linkedin and linkedin_task:
                progress.update(linkedin_task, description="LinkedIn scraping...")
                linkedin_scraper = None
                try:
                    linkedin_scraper = LinkedInScraper(self.linkedin_email, self.linkedin_password)
                    if linkedin_scraper.login():
                        rprint("[blue]LinkedIn login successful, attempting search...[/blue]")
                        linkedin_positions = linkedin_scraper.search_jobs(self.keywords, max_results=50)
                        linkedin_positions = self.filter_by_country(linkedin_positions)
                        self.all_positions.extend(linkedin_positions)
                        rprint(f"[green]✓ Scraped {len(linkedin_positions)} positions from LinkedIn[/green]")
                    else:
                        rprint("[yellow]⚠ LinkedIn login issue - credentials may need updating[/yellow]")
                except Exception as e:
                    if "timeout" in str(e).lower():
                        rprint("[yellow]⚠ LinkedIn search timed out (anti-automation measures detected)[/yellow]")
                        rprint("[blue]Academic sources are providing excellent results![/blue]")
                    else:
                        rprint(f"[yellow]⚠ LinkedIn temporarily unavailable: {str(e)[:60]}...[/yellow]")
                finally:
                    if linkedin_scraper:
                        linkedin_scraper.close()
                
                progress.update(linkedin_task, completed=1)
        
        # Process and return results
        return self.process_results()
    
    def process_results(self) -> pd.DataFrame:
        """Process and display results"""
        if not self.all_positions:
            rprint("[red]No PhD positions found![/red]")
            return pd.DataFrame()
        
        # Normalize job data format
        normalized_positions = []
        for pos in self.all_positions:
            normalized_pos = {
                "title": pos.get("title", "Unknown Title"),
                "country": pos.get("country", pos.get("location", "Various")),
                "date": pos.get("date", "Recent"),
                "link": pos.get("link", ""),
                "source": pos.get("source", "Unknown"),
                "company": pos.get("company", "Unknown Company")
            }
            normalized_positions.append(normalized_pos)
        
        # Create DataFrame
        df = pd.DataFrame(normalized_positions)
        
        # Remove duplicates
        df = df.drop_duplicates(subset=["title", "link"]).reset_index(drop=True)
        
        # Display summary
        summary_table = Table(title="📊 Search Results Summary")
        summary_table.add_column("Metric", style="cyan", no_wrap=True)
        summary_table.add_column("Value", style="green")
        
        summary_table.add_row("Total Positions", str(len(df)))
        summary_table.add_row("Keywords", self.keywords)
        summary_table.add_row("Sources", ", ".join(df["source"].unique()))
        
        if self.countries:
            summary_table.add_row("Country Filter", ", ".join(self.countries))
        
        console.print(summary_table)
        console.print()
        
        # Display results table
        results_table = Table(title="🎓 Found PhD Positions")
        results_table.add_column("Location", style="cyan", max_width=20)
        results_table.add_column("Title", style="green", max_width=60)
        results_table.add_column("Source", style="blue", max_width=15)
        results_table.add_column("Date", style="yellow", max_width=15)
        
        # Show first 25 results
        for _, row in df.head(25).iterrows():
            title = row["title"]
            if len(title) > 60:
                title = title[:57] + "..."
            
            # Handle both 'country' and 'location' fields
            location = row.get("country", row.get("location", "Various"))
            
            results_table.add_row(
                str(location)[:20],
                title,
                row["source"][:15],
                row["date"][:15]
            )
        
        console.print(results_table)
        
        if len(df) > 25:
            console.print(f"[dim]... and {len(df) - 25} more positions[/dim]")
        
        return df
    
    def save_results(self, df: pd.DataFrame, filename_base: Optional[str] = None):
        """Save results to files"""
        if filename_base is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename_base = f"PhD_Positions_{timestamp}"
        
        # Save CSV
        csv_file = f"{filename_base}.csv"
        df.to_csv(csv_file, index=False)
        rprint(f"[green]✓ Saved {len(df)} positions to {csv_file}[/green]")
        
        # Save Excel
        try:
            excel_file = f"{filename_base}.xlsx"
            df.to_excel(excel_file, index=False)
            rprint(f"[green]✓ Also saved to {excel_file}[/green]")
        except Exception:
            rprint("[yellow]Excel save failed, but CSV was saved successfully[/yellow]")
        
        return csv_file
    

def load_credentials() -> tuple[str, str]:
    """Load LinkedIn credentials from file"""
    cred_file = Path("linkedin_user_pass")
    if cred_file.exists():
        try:
            lines = cred_file.read_text().strip().split('\n')
            if len(lines) >= 2:
                return lines[0].strip(), lines[1].strip()
        except Exception:
            pass
    return "", ""