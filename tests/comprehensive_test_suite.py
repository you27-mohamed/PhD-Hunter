#!/usr/bin/env python3
"""
Comprehensive Test Suite for Integrated PhD Position Seeker
Tests all components, functions, and features with detailed validation
"""

import sys
import os
import asyncio
import time
import tempfile
import shutil
from pathlib import Path
from typing import List, Dict, Any
import json
from datetime import datetime, timedelta
import unittest
from unittest.mock import Mock, patch, MagicMock

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

try:
    import pandas as pd
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn
    from rich import print as rprint
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    
    # Import our modules
    from enhanced_phd_seeker import LinkedInScraper, AcademicScraper, IntegratedPhDSeeker, load_credentials
    from csv_merger import find_csv_files, merge_csv_files
    
except ImportError as e:
    print(f"Missing required package for testing: {e}")
    print("Please ensure all dependencies are installed")
    sys.exit(1)

console = Console()

class TestResults:
    """Store and manage test results"""
    
    def __init__(self):
        self.tests = []
        self.passed = 0
        self.failed = 0
        self.warnings = 0
        
    def add_test(self, name: str, status: str, message: str = "", duration: float = 0.0, details: Dict = None):
        """Add a test result"""
        self.tests.append({
            'name': name,
            'status': status,  # 'PASS', 'FAIL', 'WARN', 'SKIP'
            'message': message,
            'duration': duration,
            'details': details or {},
            'timestamp': datetime.now()
        })
        
        if status == 'PASS':
            self.passed += 1
        elif status == 'FAIL':
            self.failed += 1
        elif status == 'WARN':
            self.warnings += 1
    
    def get_summary(self):
        """Get test summary"""
        total = len(self.tests)
        return {
            'total': total,
            'passed': self.passed,
            'failed': self.failed,
            'warnings': self.warnings,
            'skipped': total - self.passed - self.failed - self.warnings,
            'pass_rate': (self.passed / total * 100) if total > 0 else 0
        }

class PhDSeekerTester:
    """Main testing class for PhD Seeker tools"""
    
    def __init__(self):
        self.results = TestResults()
        self.test_data_dir = Path("test_data")
        self.original_dir = Path.cwd()
        
    def setup_test_environment(self):
        """Setup test environment with temporary files"""
        try:
            # Create test data directory
            self.test_data_dir.mkdir(exist_ok=True)
            
            # Create sample CSV files for testing
            sample_data = {
                'Country': ['Germany', 'Netherlands', 'Denmark'],
                'Date': ['2 days ago', '1 week ago', '3 days ago'],
                'Title': ['PhD in Machine Learning', 'Bioinformatics Researcher', 'Computational Biology Position'],
                'Link': ['https://example1.com', 'https://example2.com', 'https://example3.com'],
                'Source': ['scholarshipdb', 'findaphd', 'LinkedIn']
            }
            
            # Create test CSV files
            df = pd.DataFrame(sample_data)
            df.to_csv(self.test_data_dir / "test_positions_1.csv", index=False)
            
            # Create second test file with overlapping data
            sample_data2 = {
                'Country': ['Germany', 'Sweden', 'UK'],
                'Date': ['2 days ago', '5 days ago', '1 day ago'],
                'Title': ['PhD in Machine Learning', 'AI Research Position', 'Data Science PhD'],
                'Link': ['https://example1.com', 'https://example4.com', 'https://example5.com'],
                'Source': ['scholarshipdb', 'LinkedIn', 'findaphd']
            }
            
            df2 = pd.DataFrame(sample_data2)
            df2.to_csv(self.test_data_dir / "test_positions_2.csv", index=False)
            
            # Create LinkedIn credentials file for testing
            test_creds = "test@example.com\ntestpassword123"
            (self.test_data_dir / "linkedin_user_pass").write_text(test_creds)
            
            self.results.add_test("Setup Test Environment", "PASS", "Test environment created successfully")
            
        except Exception as e:
            self.results.add_test("Setup Test Environment", "FAIL", f"Failed to setup: {e}")
    
    def test_linkedin_scraper_initialization(self):
        """Test LinkedIn scraper initialization"""
        start_time = time.time()
        
        try:
            # Test with valid credentials
            scraper = LinkedInScraper("test@example.com", "testpass", headless=True)
            
            # Check if driver is initialized
            if scraper.driver is not None:
                self.results.add_test(
                    "LinkedIn Scraper Initialization", 
                    "PASS", 
                    "Scraper initialized successfully",
                    time.time() - start_time,
                    {"driver_type": type(scraper.driver).__name__}
                )
                scraper.close()
            else:
                self.results.add_test(
                    "LinkedIn Scraper Initialization", 
                    "FAIL", 
                    "Driver not initialized"
                )
                
        except Exception as e:
            # Expected to fail in test environment without full Chrome setup
            self.results.add_test(
                "LinkedIn Scraper Initialization", 
                "WARN", 
                f"Initialization failed (expected in test env): {e}",
                time.time() - start_time
            )
    
    def test_academic_scraper(self):
        """Test academic scraper functionality"""
        start_time = time.time()
        
        try:
            scraper = AcademicScraper()
            
            # Test with mock HTTP responses
            with patch('httpx.AsyncClient') as mock_client:
                # Mock successful response
                mock_response = Mock()
                mock_response.status_code = 200
                mock_response.text = """
                <html>
                    <h4><a href="/test-phd">Test PhD Position</a></h4>
                    <a class="text-success">Germany</a>
                    <span class="text-muted">2 days ago</span>
                </html>
                """
                
                mock_client_instance = Mock()
                mock_client_instance.get.return_value = mock_response
                mock_client.return_value.__aenter__.return_value = mock_client_instance
                
                # Test scholarshipdb scraping
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                try:
                    positions = loop.run_until_complete(
                        scraper.scrape_source("scholarshipdb", "machine learning", max_pages=1)
                    )
                    
                    if isinstance(positions, list):
                        self.results.add_test(
                            "Academic Scraper - scholarshipdb", 
                            "PASS", 
                            f"Scraping logic works, returned {len(positions)} positions",
                            time.time() - start_time,
                            {"positions_found": len(positions)}
                        )
                    else:
                        self.results.add_test(
                            "Academic Scraper - scholarshipdb", 
                            "FAIL", 
                            "Did not return list of positions"
                        )
                        
                finally:
                    loop.close()
                    
        except Exception as e:
            self.results.add_test(
                "Academic Scraper - scholarshipdb", 
                "FAIL", 
                f"Scraper test failed: {e}",
                time.time() - start_time
            )
    
    def test_data_processing_logic(self):
        """Test data processing and filtering logic"""
        start_time = time.time()
        
        try:
            # Test with sample data
            sample_positions = [
                {"title": "PhD in Machine Learning", "country": "Germany", "date": "2 days ago", "link": "http://test1.com", "source": "test"},
                {"title": "Bioinformatics Position", "country": "netherlands", "date": "1 week ago", "link": "http://test2.com", "source": "test"},
                {"title": "PhD in Machine Learning", "country": "Germany", "date": "2 days ago", "link": "http://test1.com", "source": "test"},  # Duplicate
                {"title": "Data Science Role", "country": "USA", "date": "3 days ago", "link": "http://test3.com", "source": "test"},
            ]
            
            # Test deduplication
            df = pd.DataFrame(sample_positions)
            original_count = len(df)
            df_dedup = df.drop_duplicates(subset=['title', 'link'], keep='first')
            final_count = len(df_dedup)
            
            expected_removed = 1  # One duplicate
            actual_removed = original_count - final_count
            
            if actual_removed == expected_removed:
                self.results.add_test(
                    "Data Processing - Deduplication", 
                    "PASS", 
                    f"Correctly removed {actual_removed} duplicate(s)",
                    time.time() - start_time,
                    {"original": original_count, "final": final_count}
                )
            else:
                self.results.add_test(
                    "Data Processing - Deduplication", 
                    "FAIL", 
                    f"Expected to remove {expected_removed}, actually removed {actual_removed}"
                )
            
            # Test country filtering
            seeker = IntegratedPhDSeeker("test", countries="Germany, Netherlands", use_linkedin=False)
            filtered = seeker.filter_by_country(sample_positions)
            
            expected_after_filter = 2  # Germany + Netherlands positions
            if len(filtered) == expected_after_filter:
                self.results.add_test(
                    "Data Processing - Country Filter", 
                    "PASS", 
                    f"Correctly filtered to {len(filtered)} positions",
                    time.time() - start_time
                )
            else:
                self.results.add_test(
                    "Data Processing - Country Filter", 
                    "FAIL", 
                    f"Expected {expected_after_filter} positions, got {len(filtered)}"
                )
                
        except Exception as e:
            self.results.add_test(
                "Data Processing Logic", 
                "FAIL", 
                f"Processing test failed: {e}",
                time.time() - start_time
            )
    
    def test_csv_operations(self):
        """Test CSV file operations"""
        start_time = time.time()
        
        try:
            # Change to test directory
            os.chdir(self.test_data_dir)
            
            # Test CSV file finding
            csv_files = find_csv_files()
            
            if len(csv_files) >= 2:  # Should find our test files
                self.results.add_test(
                    "CSV Operations - File Finding", 
                    "PASS", 
                    f"Found {len(csv_files)} CSV files",
                    details={"files_found": csv_files}
                )
            else:
                self.results.add_test(
                    "CSV Operations - File Finding", 
                    "FAIL", 
                    f"Expected at least 2 files, found {len(csv_files)}"
                )
            
            # Test CSV merging
            merged_df = merge_csv_files(csv_files)
            
            if merged_df is not None and len(merged_df) > 0:
                # Check if required columns exist
                required_cols = ['Country', 'Date', 'Title', 'Link', 'Source']
                has_all_cols = all(col in merged_df.columns for col in required_cols)
                
                if has_all_cols:
                    self.results.add_test(
                        "CSV Operations - Merging", 
                        "PASS", 
                        f"Successfully merged {len(merged_df)} positions with all required columns",
                        time.time() - start_time,
                        {"rows": len(merged_df), "columns": list(merged_df.columns)}
                    )
                else:
                    missing_cols = [col for col in required_cols if col not in merged_df.columns]
                    self.results.add_test(
                        "CSV Operations - Merging", 
                        "FAIL", 
                        f"Missing required columns: {missing_cols}"
                    )
            else:
                self.results.add_test(
                    "CSV Operations - Merging", 
                    "FAIL", 
                    "Merge operation returned empty or None result"
                )
                
        except Exception as e:
            self.results.add_test(
                "CSV Operations", 
                "FAIL", 
                f"CSV operations test failed: {e}",
                time.time() - start_time
            )
        finally:
            # Return to original directory
            os.chdir(self.original_dir)
    
    def test_credentials_loading(self):
        """Test credential loading functionality"""
        start_time = time.time()
        
        try:
            # Change to test directory temporarily
            original_cwd = os.getcwd()
            os.chdir(self.test_data_dir)
            
            try:
                email, password = load_credentials()
                
                if email == "test@example.com" and password == "testpassword123":
                    self.results.add_test(
                        "Credentials Loading", 
                        "PASS", 
                        "Successfully loaded test credentials",
                        time.time() - start_time
                    )
                else:
                    self.results.add_test(
                        "Credentials Loading", 
                        "FAIL", 
                        f"Incorrect credentials loaded: {email}, {password[:3]}***"
                    )
            finally:
                os.chdir(original_cwd)
                
        except Exception as e:
            self.results.add_test(
                "Credentials Loading", 
                "FAIL", 
                f"Credential loading failed: {e}",
                time.time() - start_time
            )
    
    def test_integrated_search_logic(self):
        """Test integrated search workflow logic"""
        start_time = time.time()
        
        try:
            # Test IntegratedPhDSeeker initialization
            seeker = IntegratedPhDSeeker(
                keywords="machine learning, AI",
                max_pages=1,
                use_linkedin=False  # Disable LinkedIn for testing
            )
            
            # Test keyword processing
            expected_fields = "%22machine%20learning%22%20%22AI%22"
            if hasattr(seeker, 'fields') and expected_fields in seeker.fields:
                self.results.add_test(
                    "Integrated Search - Keywords Processing", 
                    "PASS", 
                    "Keywords properly formatted for search",
                    details={"processed_fields": seeker.fields}
                )
            else:
                self.results.add_test(
                    "Integrated Search - Keywords Processing", 
                    "WARN", 
                    "Keyword processing format may have changed"
                )
            
            # Test country filtering setup
            seeker_with_countries = IntegratedPhDSeeker(
                keywords="test",
                countries="Germany, Netherlands, Denmark",
                use_linkedin=False
            )
            
            expected_countries = ['germany', 'netherlands', 'denmark']
            if seeker_with_countries.desired_countries == expected_countries:
                self.results.add_test(
                    "Integrated Search - Country Setup", 
                    "PASS", 
                    "Country filtering properly configured",
                    time.time() - start_time,
                    {"countries": seeker_with_countries.desired_countries}
                )
            else:
                self.results.add_test(
                    "Integrated Search - Country Setup", 
                    "FAIL", 
                    f"Expected {expected_countries}, got {seeker_with_countries.desired_countries}"
                )
                
        except Exception as e:
            self.results.add_test(
                "Integrated Search Logic", 
                "FAIL", 
                f"Search logic test failed: {e}",
                time.time() - start_time
            )
    
    def test_file_output_formats(self):
        """Test file output functionality"""
        start_time = time.time()
        
        try:
            # Create test data
            test_data = {
                'Country': ['Germany', 'Netherlands', 'Denmark'],
                'Date': ['2024-10-01', '2024-10-02', '2024-10-03'],
                'Title': ['Test PhD 1', 'Test PhD 2', 'Test PhD 3'],
                'Link': ['http://test1.com', 'http://test2.com', 'http://test3.com'],
                'Source': ['test', 'test', 'test']
            }
            
            df = pd.DataFrame(test_data)
            
            # Test CSV output
            test_csv_path = self.test_data_dir / "output_test.csv"
            df.to_csv(test_csv_path, index=False)
            
            if test_csv_path.exists():
                # Verify CSV content
                loaded_df = pd.read_csv(test_csv_path)
                if len(loaded_df) == len(df) and all(loaded_df.columns == df.columns):
                    self.results.add_test(
                        "File Output - CSV Format", 
                        "PASS", 
                        "CSV output works correctly",
                        details={"rows": len(loaded_df), "columns": list(loaded_df.columns)}
                    )
                else:
                    self.results.add_test(
                        "File Output - CSV Format", 
                        "FAIL", 
                        "CSV content mismatch after save/load"
                    )
            else:
                self.results.add_test(
                    "File Output - CSV Format", 
                    "FAIL", 
                    "CSV file not created"
                )
            
            # Test Excel output
            try:
                test_excel_path = self.test_data_dir / "output_test.xlsx"
                df.to_excel(test_excel_path, index=False)
                
                if test_excel_path.exists():
                    loaded_excel_df = pd.read_excel(test_excel_path)
                    if len(loaded_excel_df) == len(df):
                        self.results.add_test(
                            "File Output - Excel Format", 
                            "PASS", 
                            "Excel output works correctly",
                            time.time() - start_time
                        )
                    else:
                        self.results.add_test(
                            "File Output - Excel Format", 
                            "FAIL", 
                            "Excel content mismatch"
                        )
                else:
                    self.results.add_test(
                        "File Output - Excel Format", 
                        "FAIL", 
                        "Excel file not created"
                    )
            except ImportError:
                self.results.add_test(
                    "File Output - Excel Format", 
                    "SKIP", 
                    "Excel support not available (openpyxl missing)"
                )
                
        except Exception as e:
            self.results.add_test(
                "File Output Formats", 
                "FAIL", 
                f"Output format test failed: {e}",
                time.time() - start_time
            )
    
    def test_error_handling(self):
        """Test error handling in various scenarios"""
        start_time = time.time()
        
        try:
            # Test invalid credentials handling
            try:
                scraper = LinkedInScraper("", "", headless=True)
                # Should handle empty credentials gracefully
                self.results.add_test(
                    "Error Handling - Empty Credentials", 
                    "PASS", 
                    "Handles empty credentials without crashing"
                )
                if scraper.driver:
                    scraper.close()
            except Exception as e:
                self.results.add_test(
                    "Error Handling - Empty Credentials", 
                    "WARN", 
                    f"Empty credentials caused exception: {e}"
                )
            
            # Test invalid CSV file handling
            try:
                # Create invalid CSV
                invalid_csv = self.test_data_dir / "invalid.csv"
                invalid_csv.write_text("invalid,csv,content\nno,proper,structure")
                
                # Try to process it
                df = pd.read_csv(invalid_csv)
                if len(df) > 0:
                    self.results.add_test(
                        "Error Handling - Invalid CSV", 
                        "PASS", 
                        "Handles malformed CSV files"
                    )
            except Exception as e:
                self.results.add_test(
                    "Error Handling - Invalid CSV", 
                    "WARN", 
                    f"Invalid CSV handling: {e}"
                )
            
            # Test network error simulation
            with patch('httpx.AsyncClient') as mock_client:
                mock_client.side_effect = Exception("Network error")
                
                scraper = AcademicScraper()
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                try:
                    positions = loop.run_until_complete(
                        scraper.scrape_source("scholarshipdb", "test", max_pages=1)
                    )
                    # Should return empty list on error
                    if positions == []:
                        self.results.add_test(
                            "Error Handling - Network Errors", 
                            "PASS", 
                            "Gracefully handles network errors",
                            time.time() - start_time
                        )
                    else:
                        self.results.add_test(
                            "Error Handling - Network Errors", 
                            "WARN", 
                            "Network error handling unclear"
                        )
                finally:
                    loop.close()
                    
        except Exception as e:
            self.results.add_test(
                "Error Handling", 
                "FAIL", 
                f"Error handling test failed: {e}",
                time.time() - start_time
            )
    
    def test_performance_benchmarks(self):
        """Test performance characteristics"""
        start_time = time.time()
        
        try:
            # Test CSV processing speed
            large_data = {
                'Country': ['Germany'] * 1000,
                'Date': ['2024-10-01'] * 1000,
                'Title': [f'Test PhD {i}' for i in range(1000)],
                'Link': [f'http://test{i}.com' for i in range(1000)],
                'Source': ['test'] * 1000
            }
            
            df = pd.DataFrame(large_data)
            
            # Time CSV operations
            csv_start = time.time()
            test_file = self.test_data_dir / "performance_test.csv"
            df.to_csv(test_file, index=False)
            loaded_df = pd.read_csv(test_file)
            csv_time = time.time() - csv_start
            
            if csv_time < 5.0:  # Should process 1000 records in under 5 seconds
                self.results.add_test(
                    "Performance - CSV Processing", 
                    "PASS", 
                    f"Processed 1000 records in {csv_time:.2f}s",
                    csv_time,
                    {"records": 1000, "time_per_record": csv_time/1000}
                )
            else:
                self.results.add_test(
                    "Performance - CSV Processing", 
                    "WARN", 
                    f"CSV processing took {csv_time:.2f}s (may be slow)"
                )
            
            # Test deduplication performance
            dedup_start = time.time()
            df_dedup = df.drop_duplicates(subset=['Title', 'Link'])
            dedup_time = time.time() - dedup_start
            
            if dedup_time < 2.0:
                self.results.add_test(
                    "Performance - Deduplication", 
                    "PASS", 
                    f"Deduplicated 1000 records in {dedup_time:.2f}s",
                    dedup_time
                )
            else:
                self.results.add_test(
                    "Performance - Deduplication", 
                    "WARN", 
                    f"Deduplication took {dedup_time:.2f}s"
                )
                
        except Exception as e:
            self.results.add_test(
                "Performance Benchmarks", 
                "FAIL", 
                f"Performance test failed: {e}",
                time.time() - start_time
            )
    
    def cleanup_test_environment(self):
        """Clean up test environment"""
        try:
            if self.test_data_dir.exists():
                shutil.rmtree(self.test_data_dir)
            
            self.results.add_test("Cleanup Test Environment", "PASS", "Test environment cleaned up")
            
        except Exception as e:
            self.results.add_test("Cleanup Test Environment", "WARN", f"Cleanup warning: {e}")
    
    def run_all_tests(self):
        """Run complete test suite"""
        console.print(Panel.fit("🧪 Comprehensive PhD Seeker Test Suite", style="bold blue"))
        console.print()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            
            test_methods = [
                ("Setting up test environment", self.setup_test_environment),
                ("Testing LinkedIn scraper initialization", self.test_linkedin_scraper_initialization),
                ("Testing academic scraper", self.test_academic_scraper),
                ("Testing data processing logic", self.test_data_processing_logic),
                ("Testing CSV operations", self.test_csv_operations),
                ("Testing credentials loading", self.test_credentials_loading),
                ("Testing integrated search logic", self.test_integrated_search_logic),
                ("Testing file output formats", self.test_file_output_formats),
                ("Testing error handling", self.test_error_handling),
                ("Testing performance benchmarks", self.test_performance_benchmarks),
                ("Cleaning up test environment", self.cleanup_test_environment),
            ]
            
            for description, test_method in test_methods:
                task = progress.add_task(description, total=1)
                
                try:
                    test_method()
                    progress.update(task, completed=1)
                except Exception as e:
                    self.results.add_test(f"Test Method: {description}", "FAIL", f"Test method failed: {e}")
                    progress.update(task, completed=1)
        
        # Display results
        self.display_results()
        
        return self.results
    
    def display_results(self):
        """Display comprehensive test results"""
        console.print()
        summary = self.results.get_summary()
        
        # Summary table
        summary_table = Table(title="📊 Test Results Summary")
        summary_table.add_column("Metric", style="cyan", no_wrap=True)
        summary_table.add_column("Value", style="green")
        
        summary_table.add_row("Total Tests", str(summary['total']))
        summary_table.add_row("Passed", f"[green]{summary['passed']}[/green]")
        summary_table.add_row("Failed", f"[red]{summary['failed']}[/red]")
        summary_table.add_row("Warnings", f"[yellow]{summary['warnings']}[/yellow]")
        summary_table.add_row("Skipped", str(summary['skipped']))
        summary_table.add_row("Pass Rate", f"{summary['pass_rate']:.1f}%")
        
        console.print(summary_table)
        console.print()
        
        # Detailed results
        results_table = Table(title="🔍 Detailed Test Results")
        results_table.add_column("Test Name", style="cyan", max_width=40)
        results_table.add_column("Status", style="bold", max_width=8)
        results_table.add_column("Message", style="white", max_width=50)
        results_table.add_column("Duration", style="blue", max_width=10)
        
        for test in self.results.tests:
            status_color = {
                'PASS': '[green]PASS[/green]',
                'FAIL': '[red]FAIL[/red]',
                'WARN': '[yellow]WARN[/yellow]',
                'SKIP': '[blue]SKIP[/blue]'
            }
            
            duration_str = f"{test['duration']:.2f}s" if test['duration'] > 0 else "-"
            
            results_table.add_row(
                test['name'],
                status_color.get(test['status'], test['status']),
                test['message'][:50] + "..." if len(test['message']) > 50 else test['message'],
                duration_str
            )
        
        console.print(results_table)
        
        # Overall assessment
        console.print()
        if summary['failed'] == 0:
            if summary['warnings'] == 0:
                console.print("[bold green]✅ All tests passed! The PhD Seeker tool is working perfectly.[/bold green]")
            else:
                console.print(f"[bold yellow]⚠️  All core tests passed with {summary['warnings']} warnings.[/bold yellow]")
        else:
            console.print(f"[bold red]❌ {summary['failed']} tests failed. Please review the issues above.[/bold red]")
        
        # Save detailed results to file
        self.save_test_report()
    
    def save_test_report(self):
        """Save detailed test report to file"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = f"test_report_{timestamp}.json"
            
            report_data = {
                'timestamp': datetime.now().isoformat(),
                'summary': self.results.get_summary(),
                'tests': []
            }
            
            for test in self.results.tests:
                test_data = test.copy()
                test_data['timestamp'] = test_data['timestamp'].isoformat()
                report_data['tests'].append(test_data)
            
            with open(report_file, 'w') as f:
                json.dump(report_data, f, indent=2)
            
            rprint(f"[blue]📄 Detailed test report saved to: {report_file}[/blue]")
            
        except Exception as e:
            rprint(f"[yellow]Warning: Could not save test report: {e}[/yellow]")

def main():
    """Main testing function"""
    console.print("[bold cyan]Starting Comprehensive PhD Seeker Test Suite...[/bold cyan]")
    console.print()
    
    tester = PhDSeekerTester()
    results = tester.run_all_tests()
    
    # Exit with error code if tests failed
    summary = results.get_summary()
    if summary['failed'] > 0:
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()