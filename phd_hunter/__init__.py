"""
PhD-Hunter

A comprehensive tool for hunting PhD positions across multiple platforms
including LinkedIn and academic job boards.
"""

__version__ = "1.0.0"
__author__ = "PhD-Hunter Contributors"
__email__ = "contributors@phd-hunter.org"

from .core import PhDHunter, load_credentials
from .linkedin_scraper import LinkedInScraper
from .academic_scraper import AcademicScraper

__all__ = ['PhDHunter', 'LinkedInScraper', 'AcademicScraper', 'load_credentials']