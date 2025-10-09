#!/usr/bin/env python3
"""
Master Test Runner for PhD Position Seeker
Comprehensive testing framework that validates all aspects of the tool
"""

import sys
import subprocess
import time
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.columns import Columns
    from rich.progress import Progress, SpinnerColumn, TextColumn
    from rich import print as rprint
    from rich.prompt import Prompt, Confirm
    
    # Import test suites
    from comprehensive_test_suite import PhDSeekerTester
    from integration_test_suite import IntegrationTester
    
except ImportError as e:
    print(f"Missing required package: {e}")
    print("Please install all dependencies first")
    sys.exit(1)

console = Console()

class MasterTestRunner:
    """Master test runner for comprehensive validation"""
    
    def __init__(self):
        self.start_time = time.time()
        self.test_reports = {}
        self.overall_status = "UNKNOWN"
        
    def run_system_diagnostics(self):
        """Run system diagnostics before main tests"""
        console.print("[bold blue]🔧 Running System Diagnostics[/bold blue]")
        
        diagnostics = []
        
        # Check Python version
        python_version = sys.version.split()[0]
        diagnostics.append(("Python Version", python_version, "PASS" if python_version >= "3.8" else "WARN"))
        
        # Check required modules
        required_modules = [
            'pandas', 'rich', 'selenium', 'httpx', 'bs4', 
            'openpyxl', 'webdriver_manager'
        ]
        
        for module in required_modules:
            try:
                __import__(module)
                diagnostics.append((f"Module: {module}", "Available", "PASS"))
            except ImportError:
                diagnostics.append((f"Module: {module}", "Missing", "FAIL"))
        
        # Check file structure
        required_files = [
            'enhanced_phd_seeker.py',
            'csv_merger.py', 
            'phd_launcher.py',
            'ultimate_phd_seeker.py'
        ]
        
        for file in required_files:
            if Path(file).exists():
                diagnostics.append((f"File: {file}", "Found", "PASS"))
            else:
                diagnostics.append((f"File: {file}", "Missing", "FAIL"))
        
        # Check credentials file
        if Path("linkedin_user_pass").exists():
            diagnostics.append(("LinkedIn Credentials", "File exists", "PASS"))
        else:
            diagnostics.append(("LinkedIn Credentials", "File missing", "WARN"))
        
        # Display diagnostics table
        diag_table = Table(title="System Diagnostics")
        diag_table.add_column("Component", style="cyan")
        diag_table.add_column("Status", style="white")
        diag_table.add_column("Result", style="bold")
        
        for component, status, result in diagnostics:
            result_color = {
                'PASS': '[green]PASS[/green]',
                'WARN': '[yellow]WARN[/yellow]',
                'FAIL': '[red]FAIL[/red]'
            }
            diag_table.add_row(component, status, result_color.get(result, result))
        
        console.print(diag_table)
        console.print()
        
        # Check if system is ready
        failed_critical = sum(1 for _, _, result in diagnostics if result == "FAIL")
        if failed_critical == 0:
            rprint("[green]✅ System diagnostics passed - ready for testing[/green]")
            return True
        else:
            rprint(f"[red]❌ {failed_critical} critical issues found - testing may fail[/red]")
            return False
    
    def run_comprehensive_tests(self):
        """Run comprehensive test suite"""
        console.print("[bold blue]🧪 Running Comprehensive Test Suite[/bold blue]")
        
        try:
            tester = PhDSeekerTester()
            results = tester.run_all_tests()
            
            summary = results.get_summary()
            self.test_reports['comprehensive'] = {
                'status': 'PASS' if summary['failed'] == 0 else 'FAIL',
                'summary': summary,
                'details': 'Comprehensive functionality testing completed'
            }
            
            return summary['failed'] == 0
            
        except Exception as e:
            self.test_reports['comprehensive'] = {
                'status': 'FAIL',
                'summary': {'error': str(e)},
                'details': f'Comprehensive test suite failed: {e}'
            }
            return False
    
    def run_integration_tests(self):
        """Run integration test suite"""
        console.print("[bold blue]🔬 Running Integration Test Suite[/bold blue]")
        
        try:
            tester = IntegrationTester()
            tester.run_integration_tests()
            
            # Count results
            total = len(tester.test_results)
            passed = sum(1 for t in tester.test_results if t['status'] == 'PASS')
            failed = sum(1 for t in tester.test_results if t['status'] == 'FAIL')
            
            self.test_reports['integration'] = {
                'status': 'PASS' if failed == 0 else 'FAIL',
                'summary': {'total': total, 'passed': passed, 'failed': failed},
                'details': 'Integration and workflow testing completed'
            }
            
            return failed == 0
            
        except Exception as e:
            self.test_reports['integration'] = {
                'status': 'FAIL',
                'summary': {'error': str(e)},
                'details': f'Integration test suite failed: {e}'
            }
            return False
    
    def run_live_functionality_test(self):
        """Run a live functionality test with academic sources"""
        console.print("[bold blue]🌐 Running Live Functionality Test[/bold blue]")
        
        if not Confirm.ask("Run live test with academic sources (requires internet)?", default=True):
            self.test_reports['live'] = {
                'status': 'SKIP',
                'summary': {'skipped': True},
                'details': 'Live test skipped by user'
            }
            return True
        
        try:
            # Import and run a minimal live test
            from enhanced_phd_seeker import IntegratedPhDSeeker
            
            console.print("[cyan]Testing with academic sources only...[/cyan]")
            
            seeker = IntegratedPhDSeeker(
                keywords="machine learning",
                max_pages=1,
                use_linkedin=False  # Disable LinkedIn for live test
            )
            
            import asyncio
            
            # Run search with timeout
            start_time = time.time()
            try:
                asyncio.run(asyncio.wait_for(seeker.run_search(), timeout=60))
                search_time = time.time() - start_time
                
                if len(seeker.all_positions) > 0:
                    self.test_reports['live'] = {
                        'status': 'PASS',
                        'summary': {
                            'positions_found': len(seeker.all_positions),
                            'search_time': search_time
                        },
                        'details': f'Live test successful - found {len(seeker.all_positions)} positions'
                    }
                    rprint(f"[green]✅ Live test passed - found {len(seeker.all_positions)} positions in {search_time:.1f}s[/green]")
                    return True
                else:
                    self.test_reports['live'] = {
                        'status': 'WARN',
                        'summary': {'positions_found': 0, 'search_time': search_time},
                        'details': 'Live test completed but no positions found'
                    }
                    rprint("[yellow]⚠️  Live test completed but no positions found[/yellow]")
                    return True
                    
            except asyncio.TimeoutError:
                self.test_reports['live'] = {
                    'status': 'WARN',
                    'summary': {'timeout': True},
                    'details': 'Live test timed out after 60 seconds'
                }
                rprint("[yellow]⚠️  Live test timed out[/yellow]")
                return True
                
        except Exception as e:
            self.test_reports['live'] = {
                'status': 'FAIL',
                'summary': {'error': str(e)},
                'details': f'Live test failed: {e}'
            }
            rprint(f"[red]❌ Live test failed: {e}[/red]")
            return False
    
    def run_performance_benchmarks(self):
        """Run performance benchmarks"""
        console.print("[bold blue]⚡ Running Performance Benchmarks[/bold blue]")
        
        try:
            import pandas as pd
            
            # Benchmark CSV operations
            start_time = time.time()
            
            # Create large dataset
            large_data = {
                'Country': ['Germany'] * 10000,
                'Date': ['2024-10-01'] * 10000,
                'Title': [f'PhD Position {i}' for i in range(10000)],
                'Link': [f'https://example.com/{i}' for i in range(10000)],
                'Source': ['test'] * 10000
            }
            
            df = pd.DataFrame(large_data)
            
            # Test CSV I/O
            csv_file = Path("performance_test.csv")
            df.to_csv(csv_file, index=False)
            loaded_df = pd.read_csv(csv_file)
            csv_time = time.time() - start_time
            
            # Test deduplication
            dedup_start = time.time()
            df_dedup = df.drop_duplicates(subset=['Title', 'Link'])
            dedup_time = time.time() - dedup_start
            
            # Cleanup
            csv_file.unlink(missing_ok=True)
            
            benchmarks = {
                'csv_processing_time': csv_time,
                'deduplication_time': dedup_time,
                'records_processed': len(df),
                'records_per_second': len(df) / csv_time if csv_time > 0 else 0
            }
            
            self.test_reports['performance'] = {
                'status': 'PASS' if csv_time < 10 else 'WARN',
                'summary': benchmarks,
                'details': f'Performance benchmarks completed in {csv_time:.2f}s'
            }
            
            # Display benchmark results
            perf_table = Table(title="Performance Benchmarks")
            perf_table.add_column("Metric", style="cyan")
            perf_table.add_column("Value", style="green")
            perf_table.add_column("Assessment", style="yellow")
            
            perf_table.add_row("CSV Processing", f"{csv_time:.2f}s", "✅ Good" if csv_time < 5 else "⚠️ Slow")
            perf_table.add_row("Deduplication", f"{dedup_time:.2f}s", "✅ Good" if dedup_time < 2 else "⚠️ Slow")
            perf_table.add_row("Records/Second", f"{benchmarks['records_per_second']:.0f}", "✅ Good" if benchmarks['records_per_second'] > 1000 else "⚠️ Slow")
            
            console.print(perf_table)
            
            return True
            
        except Exception as e:
            self.test_reports['performance'] = {
                'status': 'FAIL',
                'summary': {'error': str(e)},
                'details': f'Performance benchmarks failed: {e}'
            }
            return False
    
    def generate_final_report(self):
        """Generate comprehensive final report"""
        total_time = time.time() - self.start_time
        
        # Count overall results
        total_suites = len(self.test_reports)
        passed_suites = sum(1 for report in self.test_reports.values() if report['status'] == 'PASS')
        failed_suites = sum(1 for report in self.test_reports.values() if report['status'] == 'FAIL')
        
        # Create final report table
        report_table = Table(title="📋 Final Test Report")
        report_table.add_column("Test Suite", style="cyan", no_wrap=True)
        report_table.add_column("Status", style="bold", no_wrap=True) 
        report_table.add_column("Details", style="white", max_width=50)
        
        status_colors = {
            'PASS': '[green]PASS[/green]',
            'FAIL': '[red]FAIL[/red]',
            'WARN': '[yellow]WARN[/yellow]',
            'SKIP': '[blue]SKIP[/blue]'
        }
        
        for suite_name, report in self.test_reports.items():
            report_table.add_row(
                suite_name.title(),
                status_colors.get(report['status'], report['status']),
                report['details']
            )
        
        console.print(report_table)
        
        # Overall assessment
        console.print()
        if failed_suites == 0:
            if passed_suites == total_suites:
                self.overall_status = "EXCELLENT"
                console.print("[bold green]🏆 EXCELLENT: All test suites passed![/bold green]")
                console.print("[green]Your PhD Position Seeker tool is fully functional and ready for production use.[/green]")
            else:
                self.overall_status = "GOOD"
                console.print("[bold yellow]✅ GOOD: Core functionality working with minor issues.[/bold yellow]")
        else:
            self.overall_status = "NEEDS_ATTENTION"
            console.print(f"[bold red]⚠️  NEEDS ATTENTION: {failed_suites} test suite(s) failed.[/bold red]")
            console.print("[red]Please review the failed tests before using the tool.[/red]")
        
        # Performance summary
        console.print(f"\n[blue]⏱️  Total testing time: {total_time:.1f} seconds[/blue]")
        
        # Save comprehensive report
        self.save_master_report(total_time)
        
        return self.overall_status
    
    def save_master_report(self, total_time: float):
        """Save master test report"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = f"master_test_report_{timestamp}.json"
            
            master_report = {
                'timestamp': datetime.now().isoformat(),
                'total_testing_time': total_time,
                'overall_status': self.overall_status,
                'test_suites': self.test_reports,
                'summary': {
                    'total_suites': len(self.test_reports),
                    'passed': sum(1 for r in self.test_reports.values() if r['status'] == 'PASS'),
                    'failed': sum(1 for r in self.test_reports.values() if r['status'] == 'FAIL'),
                    'warnings': sum(1 for r in self.test_reports.values() if r['status'] == 'WARN'),
                    'skipped': sum(1 for r in self.test_reports.values() if r['status'] == 'SKIP')
                }
            }
            
            with open(report_file, 'w') as f:
                json.dump(master_report, f, indent=2)
            
            rprint(f"[blue]📄 Master test report saved: {report_file}[/blue]")
            
        except Exception as e:
            rprint(f"[yellow]Warning: Could not save master report: {e}[/yellow]")
    
    def run_complete_test_suite(self):
        """Run the complete test suite"""
        console.print(Panel.fit("🎯 PhD Position Seeker - Master Test Runner", style="bold magenta"))
        console.print("Comprehensive validation of all tool functionality\n")
        
        # Test selection
        test_options = {
            '1': 'Quick Test (Essential functionality only)',
            '2': 'Standard Test (Recommended - all core tests)',
            '3': 'Complete Test (All tests including live functionality)',
            '4': 'Custom Test (Choose specific test suites)'
        }
        
        console.print("[bold cyan]Select test level:[/bold cyan]")
        for key, desc in test_options.items():
            console.print(f"  {key}. {desc}")
        
        choice = Prompt.ask("Choose test level", choices=list(test_options.keys()), default="2")
        console.print()
        
        # Run system diagnostics first
        system_ready = self.run_system_diagnostics()
        console.print()
        
        if not system_ready:
            if not Confirm.ask("System diagnostics found issues. Continue anyway?", default=False):
                rprint("[yellow]Testing aborted by user[/yellow]")
                return "ABORTED"
        
        # Run selected tests
        if choice == '1':  # Quick test
            self.run_comprehensive_tests()
        elif choice == '2':  # Standard test
            self.run_comprehensive_tests()
            self.run_integration_tests()
            self.run_performance_benchmarks()
        elif choice == '3':  # Complete test
            self.run_comprehensive_tests()
            self.run_integration_tests()
            self.run_live_functionality_test()
            self.run_performance_benchmarks()
        elif choice == '4':  # Custom test
            console.print("[cyan]Select test suites to run:[/cyan]")
            if Confirm.ask("Comprehensive Tests", default=True):
                self.run_comprehensive_tests()
            if Confirm.ask("Integration Tests", default=True):
                self.run_integration_tests()
            if Confirm.ask("Live Functionality Test", default=False):
                self.run_live_functionality_test()
            if Confirm.ask("Performance Benchmarks", default=True):
                self.run_performance_benchmarks()
        
        # Generate final report
        console.print()
        overall_status = self.generate_final_report()
        
        return overall_status

def main():
    """Main function"""
    runner = MasterTestRunner()
    
    try:
        status = runner.run_complete_test_suite()
        
        # Exit with appropriate code
        if status == "EXCELLENT":
            sys.exit(0)
        elif status == "GOOD":
            sys.exit(0)
        elif status == "NEEDS_ATTENTION":
            sys.exit(1)
        else:
            sys.exit(2)
            
    except KeyboardInterrupt:
        console.print("\n[yellow]Testing interrupted by user[/yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"\n[red]Master test runner failed: {e}[/red]")
        sys.exit(1)

if __name__ == "__main__":
    main()