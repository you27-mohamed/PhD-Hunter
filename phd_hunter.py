#!/usr/bin/env python3
"""
Main CLI application for PhD-Hunter
Professional command-line interface for hunting PhD positions
"""

import asyncio
import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich import print as rprint

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from phd_hunter import PhDHunter, load_credentials

console = Console()


def main():
    """Main CLI interface"""
    console.print(Panel.fit(
        "🎓 PhD-Hunter", 
        subtitle="Professional PhD Position Hunting Tool",
        style="bold blue"
    ))
    console.print("Searches LinkedIn + Academic Sources (scholarshipdb.net, findaphd.com)")
    console.print()
    
    # Load default credentials
    default_email, default_password = load_credentials()
    
    # Get search parameters
    keywords = Prompt.ask(
        "🔍 Enter keywords for PhD search", 
        default="bioinformatics, computational biology, machine learning"
    )
    
    countries = Prompt.ask(
        "🌍 Filter by countries (comma-separated, leave empty for all)", 
        default=""
    )
    
    max_pages = int(Prompt.ask("📄 Maximum pages per source", default="3"))
    
    # LinkedIn setup
    use_linkedin = Confirm.ask("🔗 Include LinkedIn search?", default=True)
    linkedin_email = linkedin_password = ""
    
    if use_linkedin:
        linkedin_email = Prompt.ask("📧 LinkedIn email", default=default_email)
        linkedin_password = Prompt.ask("🔒 LinkedIn password", password=True, default=default_password)
    
    console.print()
    console.print("[bold green]🚀 Starting PhD position search...[/bold green]")
    console.print()
    
    # Create and run seeker
    seeker = PhDHunter(
        keywords=keywords,
        linkedin_email=linkedin_email,
        linkedin_password=linkedin_password,
        max_pages=max_pages,
        countries=countries,
        use_linkedin=use_linkedin
    )
    
    # Run the search
    try:
        df = asyncio.run(seeker.run_search())
        
        # Save option
        if len(df) > 0 and Confirm.ask("\n💾 Save results to file?", default=True):
            seeker.save_results(df)
            
    except KeyboardInterrupt:
        console.print("\n[yellow]Search interrupted by user[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Search error: {e}[/red]")
    
    console.print("\n[bold green]✨ Search completed![/bold green]")


if __name__ == "__main__":
    main()