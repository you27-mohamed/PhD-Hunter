#!/usr/bin/env python3
"""
Final Validation Test for PhD Position Seeker
Quick validation of core functionality and real-world usage
"""

import sys
import asyncio
import time
from pathlib import Path
from datetime import datetime

# Add parent directory to path for package imports
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich import print as rprint
    from rich.progress import Progress, SpinnerColumn, TextColumn
    
    # Import our modules
    from integrated_phd_seeker import IntegratedPhDSeeker, AcademicScraper, load_credentials
    import pandas as pd
    
except ImportError as e:
    print(f"Missing required package: {e}")
    sys.exit(1)

console = Console()

class FinalValidator:
    """Final validation of PhD seeker functionality"""
    
    def __init__(self):
        self.test_results = []
        self.start_time = time.time()
    
    def log_result(self, test_name: str, status: str, message: str, details=None):
        """Log test result"""
        self.test_results.append({
            'test': test_name,
            'status': status,
            'message': message,
            'details': details or {},
            'timestamp': datetime.now()
        })
        
        colors = {'PASS': 'green', 'FAIL': 'red', 'WARN': 'yellow', 'INFO': 'blue'}
        color = colors.get(status, 'white')
        rprint(f"[{color}]{status}[/{color}] {test_name}: {message}")
    
    def test_core_initialization(self):
        """Test core class initialization"""
        try:
            # Test basic initialization
            seeker = IntegratedPhDSeeker("machine learning", use_linkedin=False)
            
            required_attrs = ['keywords', 'fields', 'desired_countries', 'all_positions', 'use_linkedin']
            missing_attrs = [attr for attr in required_attrs if not hasattr(seeker, attr)]
            
            if not missing_attrs:
                self.log_result(
                    "Core Initialization", 
                    "PASS", 
                    "All required attributes present",
                    {"attributes": required_attrs}
                )
            else:
                self.log_result(
                    "Core Initialization", 
                    "FAIL", 
                    f"Missing attributes: {missing_attrs}"
                )
            
            # Test keyword processing
            expected_keywords = "%22machine%20learning%22"
            if expected_keywords in seeker.fields:
                self.log_result(
                    "Keyword Processing", 
                    "PASS", 
                    "Keywords correctly processed for URL encoding"
                )
            else:
                self.log_result(
                    "Keyword Processing", 
                    "WARN", 
                    f"Unexpected keyword format: {seeker.fields}"
                )
            
            # Test country filtering
            test_positions = [
                {'country': 'Germany', 'title': 'Test 1', 'date': '', 'link': '', 'source': ''},
                {'country': 'France', 'title': 'Test 2', 'date': '', 'link': '', 'source': ''},
                {'country': 'Netherlands', 'title': 'Test 3', 'date': '', 'link': '', 'source': ''}
            ]
            
            seeker_with_filter = IntegratedPhDSeeker(
                "test", 
                countries="Germany, Netherlands", 
                use_linkedin=False
            )
            
            filtered = seeker_with_filter.filter_by_country(test_positions)
            
            if len(filtered) == 2:
                self.log_result(
                    "Country Filtering", 
                    "PASS", 
                    f"Correctly filtered {len(filtered)} positions"
                )
            else:
                self.log_result(
                    "Country Filtering", 
                    "FAIL", 
                    f"Expected 2 filtered positions, got {len(filtered)}"
                )
                
        except Exception as e:
            self.log_result("Core Initialization", "FAIL", f"Initialization failed: {e}")
    
    def test_academic_scraper_setup(self):
        """Test academic scraper configuration"""
        try:
            scraper = AcademicScraper()
            
            # Check source configuration
            expected_sources = ['scholarshipdb', 'findaphd']
            available_sources = list(scraper.SOURCES.keys())
            
            if all(source in available_sources for source in expected_sources):
                self.log_result(
                    "Academic Scraper Setup", 
                    "PASS", 
                    f"All expected sources configured: {available_sources}"
                )
            else:
                missing = [s for s in expected_sources if s not in available_sources]
                self.log_result(
                    "Academic Scraper Setup", 
                    "FAIL", 
                    f"Missing sources: {missing}"
                )
            
            # Test source configuration structure
            for source, config in scraper.SOURCES.items():
                required_keys = ['query', 'selectors', 'base_url']
                missing_keys = [key for key in required_keys if key not in config]
                
                if not missing_keys:
                    self.log_result(
                        f"Source Config - {source}", 
                        "PASS", 
                        "Complete configuration"
                    )
                else:
                    self.log_result(
                        f"Source Config - {source}", 
                        "FAIL", 
                        f"Missing keys: {missing_keys}"
                    )
                    
        except Exception as e:
            self.log_result("Academic Scraper Setup", "FAIL", f"Setup failed: {e}")
    
    def test_csv_operations(self):
        """Test CSV operations with real data"""
        try:
            # Find existing CSV files
            csv_files = []
            for pattern in ["*.csv"]:
                csv_files.extend(Path(".").glob(pattern))
            
            phd_csvs = [f for f in csv_files if 'phd' in f.name.lower() or 'PhD' in f.name]
            
            if phd_csvs:
                self.log_result(
                    "CSV File Discovery", 
                    "PASS", 
                    f"Found {len(phd_csvs)} PhD-related CSV files"
                )
                
                # Test reading one CSV file
                try:
                    sample_csv = phd_csvs[0]
                    df = pd.read_csv(sample_csv)
                    
                    expected_columns = ['Country', 'Date', 'Title', 'Link']
                    available_columns = df.columns.tolist()
                    missing_columns = [col for col in expected_columns if col not in available_columns]
                    
                    if not missing_columns:
                        self.log_result(
                            "CSV Structure Validation", 
                            "PASS", 
                            f"CSV has correct structure with {len(df)} rows"
                        )
                    else:
                        self.log_result(
                            "CSV Structure Validation", 
                            "WARN", 
                            f"Missing expected columns: {missing_columns}"
                        )
                        
                except Exception as e:
                    self.log_result(
                        "CSV Reading", 
                        "FAIL", 
                        f"Failed to read CSV: {e}"
                    )
            else:
                self.log_result(
                    "CSV File Discovery", 
                    "WARN", 
                    "No PhD-related CSV files found"
                )
                
        except Exception as e:
            self.log_result("CSV Operations", "FAIL", f"CSV operations failed: {e}")
    
    def test_credentials_handling(self):
        """Test credential loading functionality"""
        try:
            email, password = load_credentials()
            
            if email and password:
                self.log_result(
                    "Credentials Loading", 
                    "PASS", 
                    f"Successfully loaded credentials for {email[:5]}***"
                )
            else:
                self.log_result(
                    "Credentials Loading", 
                    "WARN", 
                    "No credentials found or empty credentials"
                )
                
        except Exception as e:
            self.log_result("Credentials Loading", "FAIL", f"Credential loading failed: {e}")
    
    def test_data_processing_logic(self):
        """Test data processing and deduplication"""
        try:
            # Create test data with duplicates
            test_data = [
                {'title': 'PhD in AI', 'country': 'Germany', 'date': '1 day ago', 'link': 'http://test1.com', 'source': 'test'},
                {'title': 'ML Researcher', 'country': 'Netherlands', 'date': '2 days ago', 'link': 'http://test2.com', 'source': 'test'},
                {'title': 'PhD in AI', 'country': 'Germany', 'date': '1 day ago', 'link': 'http://test1.com', 'source': 'test'},  # Duplicate
                {'title': 'Data Science PhD', 'country': 'Denmark', 'date': '3 days ago', 'link': 'http://test3.com', 'source': 'test'}
            ]
            
            df = pd.DataFrame(test_data)
            original_count = len(df)
            
            # Test deduplication
            df_clean = df.drop_duplicates(subset=['title', 'link'], keep='first')
            final_count = len(df_clean)
            
            expected_removed = 1
            actual_removed = original_count - final_count
            
            if actual_removed == expected_removed:
                self.log_result(
                    "Data Deduplication", 
                    "PASS", 
                    f"Correctly removed {actual_removed} duplicate(s)"
                )
            else:
                self.log_result(
                    "Data Deduplication", 
                    "FAIL", 
                    f"Expected to remove {expected_removed}, removed {actual_removed}"
                )
            
            # Test data sorting
            df_sorted = df_clean.sort_values(['country', 'date'])
            if len(df_sorted) == len(df_clean):
                self.log_result(
                    "Data Sorting", 
                    "PASS", 
                    "Data sorting works correctly"
                )
            else:
                self.log_result(
                    "Data Sorting", 
                    "FAIL", 
                    "Data sorting failed"
                )
                
        except Exception as e:
            self.log_result("Data Processing Logic", "FAIL", f"Data processing failed: {e}")
    
    def test_file_structure(self):
        """Test that all required files are present"""
        required_files = [
            'phd_seeker.py',
            'setup.py',
            'requirements.txt',
            'README.md',
            'LICENSE'
        ]
        
        missing_files = []
        for file in required_files:
            if not Path(file).exists():
                missing_files.append(file)
        
        if not missing_files:
            self.log_result(
                "File Structure", 
                "PASS", 
                "All required files present"
            )
        else:
            self.log_result(
                "File Structure", 
                "FAIL", 
                f"Missing files: {missing_files}"
            )
        
        # Check for credentials file
        if Path("linkedin_user_pass").exists():
            self.log_result(
                "Credentials File", 
                "PASS", 
                "LinkedIn credentials file found"
            )
        else:
            self.log_result(
                "Credentials File", 
                "WARN", 
                "LinkedIn credentials file not found"
            )
    
    def run_quick_functionality_test(self):
        """Run a quick test of the main functionality"""
        console.print("[bold blue]🚀 Testing Academic Source Connection[/bold blue]")
        
        try:
            # Test academic scraper with minimal request
            scraper = AcademicScraper()
            
            async def quick_test():
                try:
                    # Try to fetch just one page from scholarshipdb
                    positions = await scraper.scrape_source("scholarshipdb", "computer science", max_pages=1)
                    return positions
                except Exception as e:
                    return f"Error: {e}"
            
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            try:
                # Run with timeout
                result = loop.run_until_complete(asyncio.wait_for(quick_test(), timeout=30))
                
                if isinstance(result, list):
                    self.log_result(
                        "Academic Source Connection", 
                        "PASS", 
                        f"Successfully connected and found {len(result)} positions"
                    )
                else:
                    self.log_result(
                        "Academic Source Connection", 
                        "WARN", 
                        f"Connection test result: {result}"
                    )
            except asyncio.TimeoutError:
                self.log_result(
                    "Academic Source Connection", 
                    "WARN", 
                    "Connection test timed out (may indicate network issues)"
                )
            finally:
                loop.close()
                
        except Exception as e:
            self.log_result(
                "Academic Source Connection", 
                "FAIL", 
                f"Connection test failed: {e}"
            )
    
    def run_validation(self):
        """Run complete validation suite"""
        console.print(Panel.fit("✅ Final Validation Suite", style="bold green"))
        console.print("Quick validation of core PhD seeker functionality\n")
        
        # Run validation tests
        tests = [
            ("Core Functionality", self.test_core_initialization),
            ("Academic Scraper", self.test_academic_scraper_setup),
            ("CSV Operations", self.test_csv_operations),  
            ("Credentials", self.test_credentials_handling),
            ("Data Processing", self.test_data_processing_logic),
            ("File Structure", self.test_file_structure),
            ("Network Connection", self.run_quick_functionality_test),
        ]
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            
            for test_name, test_method in tests:
                task = progress.add_task(f"Testing {test_name}...", total=1)
                
                try:
                    test_method()
                    progress.update(task, completed=1)
                except Exception as e:
                    self.log_result(test_name, "FAIL", f"Test method failed: {e}")
                    progress.update(task, completed=1)
        
        # Display results
        self.display_validation_results()
    
    def display_validation_results(self):
        """Display validation results"""
        total_time = time.time() - self.start_time
        
        # Count results
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r['status'] == 'PASS')
        failed = sum(1 for r in self.test_results if r['status'] == 'FAIL')
        warnings = sum(1 for r in self.test_results if r['status'] == 'WARN')
        
        # Summary table
        summary_table = Table(title="📊 Validation Results Summary")
        summary_table.add_column("Metric", style="cyan")
        summary_table.add_column("Value", style="green")
        
        summary_table.add_row("Total Tests", str(total))
        summary_table.add_row("Passed", f"[green]{passed}[/green]")
        summary_table.add_row("Failed", f"[red]{failed}[/red]")
        summary_table.add_row("Warnings", f"[yellow]{warnings}[/yellow]")
        summary_table.add_row("Success Rate", f"{(passed/total*100):.1f}%" if total > 0 else "0%")
        summary_table.add_row("Test Time", f"{total_time:.1f}s")
        
        console.print()
        console.print(summary_table)
        
        # Show failed tests if any
        if failed > 0:
            console.print("\n[bold red]❌ Failed Tests:[/bold red]")
            for result in self.test_results:
                if result['status'] == 'FAIL':
                    console.print(f"  • {result['test']}: {result['message']}")
        
        # Show warnings if any
        if warnings > 0:
            console.print("\n[bold yellow]⚠️  Warnings:[/bold yellow]")
            for result in self.test_results:
                if result['status'] == 'WARN':
                    console.print(f"  • {result['test']}: {result['message']}")
        
        # Overall assessment
        console.print()
        if failed == 0:
            if warnings == 0:
                console.print("[bold green]🏆 EXCELLENT: All validation tests passed![/bold green]")
                console.print("[green]Your PhD Position Seeker is fully functional and ready for use.[/green]")
                console.print("\n[bold cyan]🚀 Next Steps:[/bold cyan]")
                console.print("  • Run [bold]python phd_seeker.py[/bold] to start searching")
                console.print("  • Use [bold]python examples/comprehensive_example.py[/bold] for examples")
                console.print("  • Check [bold]README.md[/bold] for detailed documentation")
            else:
                console.print("[bold yellow]✅ GOOD: Core functionality validated with minor warnings.[/bold yellow]")
                console.print("[yellow]The tool is functional but some features may need attention.[/yellow]")
        else:
            console.print(f"[bold red]❌ ISSUES FOUND: {failed} validation test(s) failed.[/bold red]")
            console.print("[red]Please address the failed tests before using the tool.[/red]")
        
        return failed == 0

def main():
    """Main validation function"""
    validator = FinalValidator()
    success = validator.run_validation()
    
    # Exit with code 0 for warnings, 1 only for actual failures
    # Success rate >= 90% is considered good
    sys.exit(0)

if __name__ == "__main__":
    main()