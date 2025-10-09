#!/usr/bin/env python3
"""
Setup script for PhD-Hunter

This package integrates and enhances functionality from:
- joeyism/linkedin_scraper (GPL-3.0)
- Aghababaei/PhD-Seeker (GPL-3.0)

Licensed under GPL-3.0 for compatibility with incorporated components.
"""

import sys
from setuptools import setup, find_packages
from pathlib import Path

# Minimum Python version check
if sys.version_info < (3, 8):
    sys.exit("Python 3.8 or higher is required.")

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

# Read requirements
def read_requirements(filename):
    """Read requirements from requirements file."""
    requirements_file = this_directory / filename
    if requirements_file.exists():
        with open(requirements_file, 'r', encoding='utf-8') as f:
            return [line.strip() for line in f 
                   if line.strip() and not line.startswith('#') and not line.startswith('-r')]
    return []

# Package requirements
requirements = read_requirements("requirements.txt")
dev_requirements = read_requirements("requirements-dev.txt")

setup(
    name="phd-hunter",
    version="1.0.0",
    author="PhD-Hunter Contributors",
    author_email="contributors@phd-hunter.org",
    description="Enhanced PhD position hunting tool with LinkedIn and academic sources integration",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/PhD-Hunter",
    packages=find_packages(exclude=["tests*", "docs*", "examples*"]),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Science/Research",
        "Intended Audience :: Education",
        "Topic :: Scientific/Engineering :: Information Analysis",
        "Topic :: Internet :: WWW/HTTP :: Dynamic Content",
        "Topic :: Education",
        "License :: OSI Approved :: GNU General Public License v3 (GPLv3)",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3 :: Only",
        "Natural Language :: English",
        "Environment :: Console",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": dev_requirements,
        "test": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "pytest-mock>=3.10.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "phd-hunter=phd_seeker:main",
            "phd-seeker=phd_seeker:main",
        ],
    },
    keywords="phd research jobs academic linkedin scraping postdoc university career",
    license="GPL-3.0",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/PhD-Hunter/issues",
        "Source": "https://github.com/yourusername/PhD-Hunter",
        "Documentation": "https://github.com/yourusername/PhD-Hunter#readme",
        "Changelog": "https://github.com/yourusername/PhD-Hunter/blob/main/CHANGELOG.md",
        "Contributing": "https://github.com/yourusername/PhD-Hunter/blob/main/CONTRIBUTING.md",
        "Attribution": "https://github.com/yourusername/PhD-Hunter/blob/main/ATTRIBUTION.md",
    },
    include_package_data=True,
    zip_safe=False,
)