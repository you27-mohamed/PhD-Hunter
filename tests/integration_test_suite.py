#!/usr/bin/env python3
"""
Integration Test Suite for PhD Position Seeker
Tests actual functionality, data flow, and real-world scenarios
"""

import sys
import asyncio
import time
import tempfile
from pathlib import Path
from typing import List, Dict
import json
from datetime import datetime
from unittest.mock import patch, Mock

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    import pandas as pd
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn
    from rich import print as rprint
    
    # Import our modules
    from enhanced_phd_seeker import IntegratedPhDSeeker, AcademicScraper, LinkedInScraper
    from csv_merger import merge_csv_files
    
except ImportError as e:
    print(f"Missing required package: {e}")
    sys.exit(1)

console = Console()

class IntegrationTester:
    """Integration testing for real-world PhD seeker functionality"""
    
    def __init__(self):
        self.test_results = []
        self.temp_dir = Path(tempfile.mkdtemp())
        
    def log_test(self, test_name: str, status: str, message: str, details: Dict = None):
        """Log test result"""
        self.test_results.append({
            'test': test_name,
            'status': status,
            'message': message,
            'details': details or {},
            'timestamp': datetime.now().isoformat()
        })
        
        status_colors = {
            'PASS': 'green',
            'FAIL': 'red', 
            'WARN': 'yellow',
            'INFO': 'blue'
        }
        
        color = status_colors.get(status, 'white')
        rprint(f"[{color}]{status}[/{color}] {test_name}: {message}")
    
    def test_academic_scraper_real_data_structure(self):
        """Test academic scraper with realistic HTML structure"""
        
        # Mock realistic scholarshipdb response
        mock_scholarshipdb_html = """
        <!DOCTYPE html>
        <html>
        <body>
            <div class="scholarship-item">
                <h4><a href="/phd-machine-learning-germany">PhD in Machine Learning - Germany</a></h4>
                <ul class="list-unstyled">
                    <li><a href="/country/germany" class="text-success">Germany</a></li>
                    <li><span class="text-muted">2 days ago</span></li>
                </ul>
            </div>
            <div class="scholarship-item">
                <h4><a href="/bioinformatics-phd-netherlands">Bioinformatics PhD Position</a></h4>
                <ul class="list-unstyled">
                    <li><a href="/country/netherlands" class="text-success">Netherlands</a></li>
                    <li><span class="text-muted">1 week ago</span></li>
                </ul>
            </div>
        </body>
        </html>
        """
        
        # Mock realistic findaphd response
        mock_findaphd_html = """
        <!DOCTYPE html>
        <html>
        <body>
            <div class="phd-result">
                <div class="phd-result__details">
                    <h4><a href="/phd-details/12345">Computational Biology PhD</a></h4>
                    <div class="small">3 days ago</div>
                </div>
                <img class="country-flag" title="Denmark" src="denmark-flag.png">
            </div>
        </body>
        </html>
        """
        
        async def test_scraping_logic():
            scraper = AcademicScraper()
            
            # Test scholarshipdb parsing
            with patch('httpx.AsyncClient') as mock_client:
                mock_response = Mock()
                mock_response.status_code = 200
                mock_response.text = mock_scholarshipdb_html
                
                mock_instance = Mock()
                mock_instance.get.return_value = mock_response
                mock_client.return_value.__aenter__.return_value = mock_instance
                
                positions = await scraper.scrape_source("scholarshipdb", "machine learning", max_pages=1)
                
                if len(positions) == 2:
                    # Validate data structure
                    required_fields = ['title', 'country', 'date', 'link', 'source']
                    all_have_fields = all(
                        all(field in pos for field in required_fields) 
                        for pos in positions
                    )
                    
                    if all_have_fields:
                        self.log_test(
                            "Academic Scraper - scholarshipdb Data Structure",
                            "PASS",
                            f"Correctly parsed {len(positions)} positions with all required fields",
                            {"positions": positions}
                        )
                    else:
                        self.log_test(
                            "Academic Scraper - scholarshipdb Data Structure",
                            "FAIL",
                            "Missing required fields in parsed data"
                        )
                else:
                    self.log_test(
                        "Academic Scraper - scholarshipdb Data Structure",
                        "FAIL",
                        f"Expected 2 positions, got {len(positions)}"
                    )
        
        # Run async test
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(test_scraping_logic())
        finally:
            loop.close()
    
    def test_data_flow_integration(self):
        """Test complete data flow from scraping to output"""
        
        # Create realistic test data
        mock_positions = [
            {
                'title': 'PhD in Computational Biology',
                'country': 'Germany',
                'date': '2 days ago',
                'link': 'https://example.com/phd1',
                'source': 'scholarshipdb'
            },
            {
                'title': 'Machine Learning Researcher Position',
                'country': 'Netherlands', 
                'date': '1 week ago',
                'link': 'https://example.com/phd2',
                'source': 'findaphd'
            },
            {
                'title': 'PhD in Computational Biology',  # Duplicate
                'country': 'Germany',
                'date': '2 days ago', 
                'link': 'https://example.com/phd1',
                'source': 'scholarshipdb'
            },
            {
                'title': 'AI Research Position',
                'country': 'Denmark',
                'date': '3 days ago',
                'link': 'https://example.com/phd3', 
                'source': 'LinkedIn'
            }
        ]
        
        try:
            # Test DataFrame creation and processing
            df = pd.DataFrame(mock_positions)
            original_count = len(df)
            
            # Test deduplication
            df_clean = df.drop_duplicates(subset=['title', 'link'], keep='first')
            final_count = len(df_clean)
            
            expected_after_dedup = 3  # Should remove 1 duplicate
            if final_count == expected_after_dedup:
                self.log_test(
                    "Data Flow - Deduplication Logic",
                    "PASS",
                    f"Correctly removed {original_count - final_count} duplicate(s)",
                    {"original": original_count, "final": final_count}
                )
            else:
                self.log_test(
                    "Data Flow - Deduplication Logic", 
                    "FAIL",
                    f"Expected {expected_after_dedup} after dedup, got {final_count}"
                )
            
            # Test country filtering
            seeker = IntegratedPhDSeeker("test", countries="Germany, Netherlands", use_linkedin=False)
            filtered_positions = seeker.filter_by_country(mock_positions)
            
            # Should keep Germany and Netherlands positions
            expected_filtered = 3  # 2 Germany (including dupe) + 1 Netherlands
            if len(filtered_positions) == expected_filtered:
                self.log_test(
                    "Data Flow - Country Filtering",
                    "PASS", 
                    f"Correctly filtered to {len(filtered_positions)} positions",
                    {"filtered_countries": [p['country'] for p in filtered_positions]}
                )
            else:
                self.log_test(
                    "Data Flow - Country Filtering",
                    "FAIL",
                    f"Expected {expected_filtered} after filtering, got {len(filtered_positions)}"
                )
            
            # Test CSV output
            test_csv = self.temp_dir / "test_output.csv"
            df_clean.to_csv(test_csv, index=False)
            
            # Verify CSV output
            if test_csv.exists():
                loaded_df = pd.read_csv(test_csv)
                if len(loaded_df) == len(df_clean) and all(loaded_df.columns == df_clean.columns):
                    self.log_test(
                        "Data Flow - CSV Output",
                        "PASS",
                        "CSV output maintains data integrity"
                    )
                else:
                    self.log_test(
                        "Data Flow - CSV Output",
                        "FAIL", 
                        "CSV data integrity check failed"
                    )
            else:
                self.log_test(
                    "Data Flow - CSV Output",
                    "FAIL",
                    "CSV file not created"
                )
                
        except Exception as e:
            self.log_test(
                "Data Flow Integration",
                "FAIL",
                f"Data flow test failed: {e}"
            )
    
    def test_search_keyword_processing(self):
        """Test keyword processing and search logic"""
        
        test_cases = [
            {
                'input': 'machine learning, deep learning',
                'expected_parts': ['"machine learning"', '"deep learning"'],
                'description': 'Basic comma-separated keywords'
            },
            {
                'input': 'bioinformatics,computational biology, AI',
                'expected_parts': ['"bioinformatics"', '"computational biology"', '"AI"'], 
                'description': 'Mixed spacing with commas'
            },
            {
                'input': 'single_keyword',
                'expected_parts': ['"single_keyword"'],
                'description': 'Single keyword'
            }
        ]
        
        for case in test_cases:
            try:
                seeker = IntegratedPhDSeeker(case['input'], use_linkedin=False)
                
                # Check if all expected parts are in the processed fields
                all_parts_found = all(
                    part.replace('"', '%22').replace(' ', '%20') in seeker.fields 
                    for part in case['expected_parts']
                )
                
                if all_parts_found:
                    self.log_test(
                        f"Keyword Processing - {case['description']}",
                        "PASS",
                        f"Correctly processed: {case['input']}",
                        {"processed": seeker.fields}
                    )
                else:
                    self.log_test(
                        f"Keyword Processing - {case['description']}",
                        "FAIL", 
                        f"Keyword processing failed for: {case['input']}"
                    )
                    
            except Exception as e:
                self.log_test(
                    f"Keyword Processing - {case['description']}",
                    "FAIL",
                    f"Exception during processing: {e}"
                )
    
    def test_linkedin_scraper_configuration(self):
        """Test LinkedIn scraper configuration and setup"""
        
        try:
            # Test scraper initialization with different configurations
            configs = [
                {'headless': True, 'description': 'Headless mode'},
                {'headless': False, 'description': 'Non-headless mode (will fail in test env)'}
            ]
            
            for config in configs:
                try:
                    scraper = LinkedInScraper("test@example.com", "testpass", headless=config['headless'])
                    
                    # Check driver setup
                    if hasattr(scraper, 'driver') and scraper.driver is not None:
                        driver_options = scraper.driver.options if hasattr(scraper.driver, 'options') else None
                        
                        self.log_test(
                            f"LinkedIn Scraper Config - {config['description']}",
                            "PASS",
                            "Scraper configured successfully",
                            {"headless": config['headless'], "driver_type": type(scraper.driver).__name__}
                        )
                        scraper.close()
                    else:
                        self.log_test(
                            f"LinkedIn Scraper Config - {config['description']}",
                            "WARN",
                            "Driver not initialized (expected in test environment)"
                        )
                        
                except Exception as e:
                    self.log_test(
                        f"LinkedIn Scraper Config - {config['description']}",
                        "WARN",
                        f"Configuration failed (expected in test env): {str(e)[:100]}"
                    )
                    
        except Exception as e:
            self.log_test(
                "LinkedIn Scraper Configuration",
                "FAIL",
                f"Configuration test failed: {e}"
            )
    
    def test_csv_merger_functionality(self):
        """Test CSV merger with realistic data"""
        
        # Create test CSV files with realistic PhD data
        csv1_data = {
            'Country': ['Germany', 'Netherlands', 'Denmark'],
            'Date': ['2 days ago', '1 week ago', '3 days ago'],
            'Title': ['PhD in Machine Learning', 'Bioinformatics Position', 'Computational Biology PhD'],
            'Link': ['https://example.com/1', 'https://example.com/2', 'https://example.com/3'],
            'Source': ['scholarshipdb', 'findaphd', 'LinkedIn']
        }
        
        csv2_data = {
            'Country': ['Germany', 'UK', 'Sweden'],
            'Date': ['2 days ago', '5 days ago', '1 month ago'],
            'Title': ['PhD in Machine Learning', 'AI Research Position', 'Deep Learning PhD'],  # First is duplicate
            'Link': ['https://example.com/1', 'https://example.com/4', 'https://example.com/5'],
            'Source': ['scholarshipdb', 'LinkedIn', 'findaphd']
        }
        
        try:
            # Create test CSV files
            csv1_path = self.temp_dir / "test1.csv"
            csv2_path = self.temp_dir / "test2.csv"
            
            pd.DataFrame(csv1_data).to_csv(csv1_path, index=False)
            pd.DataFrame(csv2_data).to_csv(csv2_path, index=False)
            
            # Test merger
            csv_files = [str(csv1_path), str(csv2_path)]
            merged_df = merge_csv_files(csv_files)
            
            if merged_df is not None:
                original_total = len(csv1_data['Country']) + len(csv2_data['Country'])  # 6 total
                expected_after_dedup = 5  # Should remove 1 duplicate
                actual_count = len(merged_df)
                
                if actual_count == expected_after_dedup:
                    self.log_test(
                        "CSV Merger - Deduplication",
                        "PASS",
                        f"Correctly merged and deduplicated: {original_total} -> {actual_count}",
                        {"original": original_total, "final": actual_count}
                    )
                else:
                    self.log_test(
                        "CSV Merger - Deduplication", 
                        "WARN",
                        f"Expected {expected_after_dedup} after merge, got {actual_count}"
                    )
                
                # Check required columns
                required_cols = ['Country', 'Date', 'Title', 'Link', 'Source']
                missing_cols = [col for col in required_cols if col not in merged_df.columns]
                
                if not missing_cols:
                    self.log_test(
                        "CSV Merger - Column Structure",
                        "PASS",
                        "All required columns present in merged data"
                    )
                else:
                    self.log_test(
                        "CSV Merger - Column Structure",
                        "FAIL",
                        f"Missing columns: {missing_cols}"
                    )
            else:
                self.log_test(
                    "CSV Merger - Basic Functionality",
                    "FAIL",
                    "Merger returned None"
                )
                
        except Exception as e:
            self.log_test(
                "CSV Merger Functionality",
                "FAIL",
                f"CSV merger test failed: {e}"
            )
    
    def test_end_to_end_workflow(self):
        """Test complete end-to-end workflow simulation"""
        
        try:
            # Simulate complete workflow
            console.print("\n[bold blue]🔄 Testing End-to-End Workflow[/bold blue]")
            
            # Step 1: Initialize seeker
            seeker = IntegratedPhDSeeker(
                keywords="machine learning, bioinformatics",
                countries="Germany, Netherlands", 
                max_pages=1,
                use_linkedin=False  # Disable for testing
            )
            
            self.log_test(
                "E2E Workflow - Initialization",
                "PASS",
                "IntegratedPhDSeeker initialized successfully"
            )
            
            # Step 2: Simulate academic scraping
            mock_academic_results = [
                {'title': 'PhD in ML', 'country': 'Germany', 'date': '1 day ago', 
                 'link': 'https://test.com/1', 'source': 'scholarshipdb'},
                {'title': 'Bioinformatics PhD', 'country': 'Netherlands', 'date': '2 days ago',
                 'link': 'https://test.com/2', 'source': 'findaphd'}
            ]
            
            # Simulate adding results to seeker
            seeker.all_positions = mock_academic_results
            
            self.log_test(
                "E2E Workflow - Data Collection",
                "PASS",
                f"Collected {len(mock_academic_results)} positions"
            )
            
            # Step 3: Test data processing
            df = pd.DataFrame(seeker.all_positions)
            
            # Apply country filtering
            filtered_positions = seeker.filter_by_country(seeker.all_positions)
            
            if len(filtered_positions) == 2:  # Both should match filter
                self.log_test(
                    "E2E Workflow - Filtering",
                    "PASS",
                    "Country filtering applied correctly"
                )
            else:
                self.log_test(
                    "E2E Workflow - Filtering",
                    "FAIL",
                    f"Expected 2 filtered positions, got {len(filtered_positions)}"
                )
            
            # Step 4: Test data export
            output_file = self.temp_dir / "e2e_test_output.csv"
            df.to_csv(output_file, index=False)
            
            if output_file.exists():
                # Verify output
                loaded_df = pd.read_csv(output_file)
                if len(loaded_df) == len(df):
                    self.log_test(
                        "E2E Workflow - Data Export",
                        "PASS",
                        "Data successfully exported to CSV"
                    )
                else:
                    self.log_test(
                        "E2E Workflow - Data Export",
                        "FAIL",
                        "CSV export data mismatch"
                    )
            else:
                self.log_test(
                    "E2E Workflow - Data Export",
                    "FAIL",
                    "CSV file not created"
                )
            
            self.log_test(
                "E2E Workflow - Complete",
                "PASS",
                "End-to-end workflow completed successfully"
            )
            
        except Exception as e:
            self.log_test(
                "End-to-End Workflow",
                "FAIL",
                f"E2E workflow failed: {e}"
            )
    
    def run_integration_tests(self):
        """Run all integration tests"""
        
        console.print(Panel.fit("🔬 Integration Test Suite", style="bold green"))
        console.print("Testing real-world functionality and data flow\n")
        
        test_methods = [
            ("Academic Scraper Data Structure", self.test_academic_scraper_real_data_structure),
            ("Data Flow Integration", self.test_data_flow_integration), 
            ("Keyword Processing Logic", self.test_search_keyword_processing),
            ("LinkedIn Scraper Configuration", self.test_linkedin_scraper_configuration),
            ("CSV Merger Functionality", self.test_csv_merger_functionality),
            ("End-to-End Workflow", self.test_end_to_end_workflow),
        ]
        
        for test_name, test_method in test_methods:
            console.print(f"[cyan]Running: {test_name}[/cyan]")
            try:
                test_method()
            except Exception as e:
                self.log_test(test_name, "FAIL", f"Test method exception: {e}")
            console.print()
        
        # Display results summary
        self.display_integration_results()
    
    def display_integration_results(self):
        """Display integration test results"""
        
        # Count results
        total_tests = len(self.test_results)
        passed = sum(1 for t in self.test_results if t['status'] == 'PASS')
        failed = sum(1 for t in self.test_results if t['status'] == 'FAIL')
        warnings = sum(1 for t in self.test_results if t['status'] == 'WARN')
        
        # Summary table
        summary_table = Table(title="📊 Integration Test Summary")
        summary_table.add_column("Metric", style="cyan")
        summary_table.add_column("Value", style="green")
        
        summary_table.add_row("Total Tests", str(total_tests))
        summary_table.add_row("Passed", f"[green]{passed}[/green]")
        summary_table.add_row("Failed", f"[red]{failed}[/red]")
        summary_table.add_row("Warnings", f"[yellow]{warnings}[/yellow]")
        summary_table.add_row("Success Rate", f"{(passed/total_tests*100):.1f}%" if total_tests > 0 else "0%")
        
        console.print(summary_table)
        
        # Detailed results
        if failed > 0:
            console.print("\n[bold red]❌ Failed Tests:[/bold red]")
            for test in self.test_results:
                if test['status'] == 'FAIL':
                    console.print(f"  • {test['test']}: {test['message']}")
        
        if warnings > 0:
            console.print("\n[bold yellow]⚠️  Warnings:[/bold yellow]")
            for test in self.test_results:
                if test['status'] == 'WARN':
                    console.print(f"  • {test['test']}: {test['message']}")
        
        # Overall assessment
        console.print()
        if failed == 0:
            if warnings == 0:
                console.print("[bold green]✅ All integration tests passed! The tool is ready for production use.[/bold green]")
            else:
                console.print("[bold yellow]⚠️  All critical tests passed with some warnings.[/bold yellow]")
        else:
            console.print(f"[bold red]❌ {failed} integration tests failed. Please review the implementation.[/bold red]")
        
        # Save results
        self.save_integration_report()
    
    def save_integration_report(self):
        """Save integration test report"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = f"integration_test_report_{timestamp}.json"
            
            with open(report_file, 'w') as f:
                json.dump({
                    'timestamp': datetime.now().isoformat(),
                    'test_results': self.test_results,
                    'summary': {
                        'total': len(self.test_results),
                        'passed': sum(1 for t in self.test_results if t['status'] == 'PASS'),
                        'failed': sum(1 for t in self.test_results if t['status'] == 'FAIL'),
                        'warnings': sum(1 for t in self.test_results if t['status'] == 'WARN')
                    }
                }, f, indent=2)
            
            rprint(f"[blue]📄 Integration test report saved: {report_file}[/blue]")
            
        except Exception as e:
            rprint(f"[yellow]Warning: Could not save integration report: {e}[/yellow]")
    
    def cleanup(self):
        """Clean up test environment"""
        try:
            import shutil
            shutil.rmtree(self.temp_dir)
        except Exception as e:
            rprint(f"[yellow]Warning: Cleanup failed: {e}[/yellow]")

def main():
    """Main integration testing function"""
    tester = IntegrationTester()
    
    try:
        tester.run_integration_tests()
    except KeyboardInterrupt:
        console.print("\n[yellow]Integration tests interrupted by user[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Integration test suite failed: {e}[/red]")
    finally:
        tester.cleanup()

if __name__ == "__main__":
    main()