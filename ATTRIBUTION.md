# Attribution and License Compliance

This document provides detailed attribution for all third-party code and libraries used in this project.

## GPL-3.0 Licensed Components

### 1. LinkedIn Scraper Integration
- **Original Project**: [joeyism/linkedin_scraper](https://github.com/joeyism/linkedin_scraper)
- **Author**: Joey Sham (@joeyism)
- **Original License**: GPL-3.0
- **Files Affected**: `integrated_phd_seeker/linkedin_scraper.py`
- **Modifications Made**:
  - Enhanced with PhD-specific search strategies
  - Added posts scraping functionality
  - Added people search functionality
  - Implemented all-time period searching (removed date restrictions)
  - Added multiple search strategies with fallback mechanisms
  - Enhanced anti-detection measures
  - Added comprehensive error handling
  - Integrated with Rich UI progress tracking

### 2. PhD-Seeker Methodology
- **Original Project**: [Aghababaei/PhD-Seeker](https://github.com/Aghababaei/PhD-Seeker)
- **Authors**: 
  - Amin Aghababaei (@Aghababaei)
  - Javad Razavian (@javadr)
- **Original License**: GPL-3.0
- **Files Affected**: `integrated_phd_seeker/academic_scraper.py`
- **Inspiration Taken**:
  - Academic source scraping methodology
  - Data structure and CSV export patterns
  - Basic web scraping approach for academic sites
- **Original Contributions**:
  - Complete rewrite using async/await patterns
  - Integration with LinkedIn functionality
  - Rich UI integration
  - Enhanced error handling and retry mechanisms
  - Comprehensive testing framework

## MIT Licensed Components (Original Work)

The following components are original contributions and are licensed under MIT:

### Core Integration
- `integrated_phd_seeker/core.py` - Main orchestration and integration logic
- `integrated_phd_seeker/__init__.py` - Package initialization

### CLI Interface
- `phd_seeker.py` - Rich CLI interface with progress tracking

### Testing Framework
- `tests/` - Entire testing framework (90%+ coverage)
- All test files and validation scripts

### Documentation and Project Structure
- `README.md` - Comprehensive documentation
- `setup.py` - Professional package setup
- `.gitignore` - Project-specific ignore rules
- `examples/` - Usage examples and demonstrations
- `docs/` - Additional documentation

## Third-Party Libraries

### Core Dependencies
- **Rich** - Apache 2.0 License - Terminal UI framework
- **Selenium** - Apache 2.0 License - Web automation
- **Pandas** - BSD 3-Clause License - Data manipulation
- **httpx** - BSD 3-Clause License - HTTP client
- **BeautifulSoup4** - MIT License - HTML parsing
- **webdriver-manager** - Apache 2.0 License - ChromeDriver management

### Development Dependencies
- **pytest** - MIT License - Testing framework
- **black** - MIT License - Code formatting
- **mypy** - MIT License - Type checking

## License Compatibility

This project uses GPL-3.0 license to ensure compatibility with the incorporated GPL-3.0 licensed components. All original contributions maintain this license for consistency.

### License Matrix
| Component | Original License | Our License | Compatible |
|-----------|------------------|-------------|------------|
| LinkedIn Scraper | GPL-3.0 | GPL-3.0 | ✅ Yes |
| PhD-Seeker (methodology) | GPL-3.0 | GPL-3.0 | ✅ Yes |
| Original Core Code | MIT → GPL-3.0 | GPL-3.0 | ✅ Yes |
| Rich | Apache 2.0 | GPL-3.0 | ✅ Yes |
| Selenium | Apache 2.0 | GPL-3.0 | ✅ Yes |
| Pandas | BSD 3-Clause | GPL-3.0 | ✅ Yes |

## Compliance Checklist

- ✅ **Source Code Available**: Full source code provided in repository
- ✅ **License File**: GPL-3.0 license included in LICENSE file
- ✅ **Attribution**: Proper attribution to original authors
- ✅ **Modification Notice**: Clear indication of modifications made
- ✅ **Copyright Notice**: Appropriate copyright notices maintained
- ✅ **No Additional Restrictions**: No additional restrictions imposed
- ✅ **Install Instructions**: Clear installation and usage instructions
- ✅ **Build Instructions**: Complete build and development setup

## Contact for License Questions

For any questions regarding licensing or attribution, please:
1. Open an issue in the GitHub repository
2. Contact the project maintainers
3. Review the original projects' licenses for specific requirements

## Acknowledgments

Special thanks to:
- **Joey Sham** for the excellent LinkedIn scraping foundation
- **Amin Aghababaei** and **Javad Razavian** for the academic scraping methodology
- The open source community for the excellent libraries that make this project possible
- All contributors who help improve this tool for the academic community

---

*This attribution file is maintained to ensure full compliance with all licensing requirements and to properly credit the excellent work of the open source community.*