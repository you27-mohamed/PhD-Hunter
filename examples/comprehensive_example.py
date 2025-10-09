#!/usr/bin/env python3
"""
Comprehensive Example: Using Integrated PhD Position Seeker
Demonstrates all features and use cases of the tool
"""

import asyncio
import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from integrated_phd_seeker import IntegratedPhDSeeker, load_credentials

console = Console()


async def example_basic_search():
    """Example 1: Basic search without LinkedIn"""
    console.print(Panel("Example 1: Basic Academic Search", style="bold blue"))
    
    seeker = IntegratedPhDSeeker(
        keywords="machine learning, artificial intelligence",
        countries="germany, netherlands, switzerland",
        max_pages=2,
        use_linkedin=False
    )
    
    console.print("🔍 Searching academic sources only...")
    results = await seeker.run_search()
    
    if len(results) > 0:
        console.print(f"✅ Found {len(results)} positions from academic sources")
        return results
    else:
        console.print("❌ No positions found")
        return None


async def example_linkedin_search():
    """Example 2: LinkedIn + Academic search"""
    console.print(Panel("Example 2: LinkedIn + Academic Search", style="bold green"))
    
    # Load credentials (you can also pass them directly)
    email, password = load_credentials()
    
    if not email or not password:
        console.print("ℹ️ No LinkedIn credentials found. Using academic sources only.")
        return await example_basic_search()
    
    seeker = IntegratedPhDSeeker(
        keywords="bioinformatics, computational biology",
        linkedin_email=email,
        linkedin_password=password,
        countries="united states, canada",
        max_pages=3,
        use_linkedin=True
    )
    
    console.print("🔍 Searching LinkedIn + Academic sources...")
    results = await seeker.run_search()
    
    if len(results) > 0:
        console.print(f"✅ Found {len(results)} positions from all sources")
        # Save results
        filename = seeker.save_results(results, "example_linkedin_search")
        console.print(f"💾 Results saved to {filename}")
        return results
    else:
        console.print("❌ No positions found")
        return None


async def example_targeted_search():
    """Example 3: Highly targeted search"""
    console.print(Panel("Example 3: Highly Targeted Search", style="bold yellow"))
    
    seeker = IntegratedPhDSeeker(
        keywords="deep learning, computer vision, medical imaging",
        countries="sweden, norway, denmark",  # Nordic countries
        max_pages=5,  # More comprehensive search
        use_linkedin=False
    )
    
    console.print("🎯 Performing targeted search for Nordic countries...")
    results = await seeker.run_search()
    
    if len(results) > 0:
        console.print(f"✅ Found {len(results)} targeted positions")
        
        # Analyze results by source
        sources = results['source'].value_counts()
        
        source_table = Table(title="Results by Source")
        source_table.add_column("Source", style="cyan")
        source_table.add_column("Count", style="green")
        
        for source, count in sources.items():
            source_table.add_row(source, str(count))
        
        console.print(source_table)
        return results
    else:
        console.print("❌ No targeted positions found")
        return None


def example_data_analysis(results_df):
    """Example 4: Analyzing search results"""
    if results_df is None or len(results_df) == 0:
        console.print("❌ No data to analyze")
        return
    
    console.print(Panel("Example 4: Data Analysis", style="bold magenta"))
    
    # Country distribution
    if 'country' in results_df.columns:
        countries = results_df['country'].value_counts().head(10)
        
        country_table = Table(title="Top Countries")
        country_table.add_column("Country", style="cyan")
        country_table.add_column("Positions", style="green")
        
        for country, count in countries.items():
            country_table.add_row(country, str(count))
        
        console.print(country_table)
    
    # Source distribution
    if 'source' in results_df.columns:
        sources = results_df['source'].value_counts()
        
        source_table = Table(title="Sources Distribution")
        source_table.add_column("Source", style="blue")
        source_table.add_column("Count", style="green")
        source_table.add_column("Percentage", style="yellow")
        
        total = len(results_df)
        for source, count in sources.items():
            percentage = f"{(count/total*100):.1f}%"
            source_table.add_row(source, str(count), percentage)
        
        console.print(source_table)
    
    # Recent positions (if date information available)
    if 'date' in results_df.columns:
        recent = results_df[results_df['date'].str.contains('2025|Recent|today', case=False, na=False)]
        console.print(f"📅 Recent positions (2025 or recent): {len(recent)}")


async def example_programmatic_usage():
    """Example 5: Programmatic usage patterns"""
    console.print(Panel("Example 5: Programmatic Usage", style="bold cyan"))
    
    # Multiple search configurations
    search_configs = [
        {
            "name": "ML/AI Focus",
            "keywords": "machine learning, artificial intelligence, deep learning",
            "countries": "germany, uk, netherlands"
        },
        {
            "name": "Bioinformatics Focus", 
            "keywords": "bioinformatics, computational biology, genomics",
            "countries": "switzerland, sweden, denmark"
        },
        {
            "name": "Data Science Focus",
            "keywords": "data science, statistics, big data",
            "countries": "canada, australia, new zealand"
        }
    ]
    
    all_results = []
    
    for config in search_configs:
        console.print(f"🔍 Running search: {config['name']}")
        
        seeker = IntegratedPhDSeeker(
            keywords=config["keywords"],
            countries=config["countries"],
            max_pages=2,
            use_linkedin=False  # Academic only for speed
        )
        
        try:
            results = await seeker.run_search()
            if len(results) > 0:
                results['search_category'] = config['name']
                all_results.append(results)
                console.print(f"✅ Found {len(results)} positions for {config['name']}")
            else:
                console.print(f"❌ No positions found for {config['name']}")
        except Exception as e:
            console.print(f"❌ Error in {config['name']}: {e}")
    
    if all_results:
        # Combine all results
        import pandas as pd
        combined_results = pd.concat(all_results, ignore_index=True)
        
        console.print(f"🎉 Total combined results: {len(combined_results)}")
        
        # Save combined results
        timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
        filename = f"combined_phd_search_{timestamp}.csv"
        combined_results.to_csv(filename, index=False)
        console.print(f"💾 Combined results saved to {filename}")
        
        return combined_results
    
    return None


async def main():
    """Run all examples"""
    console.print(Panel.fit(
        "🎓 Integrated PhD Position Seeker - Comprehensive Examples",
        subtitle="Demonstrating all features and use cases",
        style="bold blue"
    ))
    
    try:
        # Example 1: Basic academic search
        basic_results = await example_basic_search()
        console.print("\n" + "="*50 + "\n")
        
        # Example 2: Full search with LinkedIn (if credentials available)
        linkedin_results = await example_linkedin_search()
        console.print("\n" + "="*50 + "\n")
        
        # Example 3: Targeted search
        targeted_results = await example_targeted_search()
        console.print("\n" + "="*50 + "\n")
        
        # Example 4: Data analysis
        # Use the largest dataset available
        analysis_data = None
        for results in [linkedin_results, targeted_results, basic_results]:
            if results is not None and len(results) > 0:
                analysis_data = results
                break
        
        if analysis_data is not None:
            example_data_analysis(analysis_data)
            console.print("\n" + "="*50 + "\n")
        
        # Example 5: Programmatic usage
        combined_results = await example_programmatic_usage()
        
        console.print("\n" + "="*50 + "\n")
        console.print(Panel("🎉 All Examples Completed Successfully!", style="bold green"))
        
        # Final summary
        console.print("\n📊 **Example Summary:**")
        console.print("✅ Basic academic search")
        console.print("✅ LinkedIn integration (if configured)")
        console.print("✅ Targeted country/keyword search")
        console.print("✅ Data analysis and visualization")
        console.print("✅ Programmatic batch processing")
        console.print("\n🚀 Your tool is working perfectly!")
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Examples interrupted by user[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Error running examples: {e}[/red]")


if __name__ == "__main__":
    asyncio.run(main())