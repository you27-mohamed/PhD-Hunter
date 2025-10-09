# Contributing to PhD-Hunter

Thank you for your interest in contributing! This project builds upon GPL-3.0 licensed work and maintains high standards for code quality and legal compliance.

## 📋 Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [Getting Started](#getting-started)
3. [Development Setup](#development-setup)
4. [License Compliance](#license-compliance)
5. [Contribution Guidelines](#contribution-guidelines)
6. [Testing Requirements](#testing-requirements)
7. [Code Style](#code-style)
8. [Pull Request Process](#pull-request-process)
9. [Issue Reporting](#issue-reporting)

## Code of Conduct

This project follows a welcoming and inclusive approach:
- Be respectful and professional
- Welcome newcomers and help them learn
- Focus on constructive feedback
- Respect academic and open source values

## Getting Started

### Prerequisites
- Python 3.8 or higher
- Git
- Google Chrome (for LinkedIn functionality)
- Virtual environment tool (venv, conda, etc.)

### Fork and Clone
1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/yourusername/integrated-phd-seeker.git
   cd integrated-phd-seeker
   ```

## Development Setup

### 1. Environment Setup
```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install development dependencies
pip install -r requirements.txt

# Install the package in development mode
pip install -e .
```

### 2. Verify Setup
```bash
# Run quick validation
python tests/final_validation.py

# Run main application
python phd_seeker.py
```

## License Compliance

**IMPORTANT**: This project uses GPL-3.0 license due to incorporated GPL-3.0 components.

### Key Requirements:
- All contributions must be compatible with GPL-3.0
- Include proper attribution for any third-party code
- Maintain copyright notices
- Document any modifications to existing GPL-3.0 code

### Components and Licenses:
- **LinkedIn Functionality**: GPL-3.0 (derived from joeyism/linkedin_scraper)
- **Academic Scraping**: GPL-3.0 (inspired by Aghababaei/PhD-Seeker)
- **Original Contributions**: GPL-3.0 (for consistency)

## Contribution Guidelines

### Types of Contributions

#### 🐛 Bug Fixes
- Fix LinkedIn scraping issues
- Resolve academic source parsing problems
- Address CLI interface bugs
- Improve error handling

#### ✨ New Features
1. **Additional Academic Sources**
   - Research new academic job boards
   - Implement scrapers following existing patterns
   - Ensure consistent data structure

2. **LinkedIn Enhancements**
   - Improve anti-detection measures
   - Add new search strategies
   - Enhance post and people search

3. **CLI Improvements**
   - Better user experience
   - Additional output formats
   - Enhanced filtering options

4. **Testing and Quality**
   - Increase test coverage
   - Add integration tests
   - Performance improvements

#### 📖 Documentation
- Improve README
- Add usage examples
- API documentation
- Tutorial content

### File Organization

When contributing, follow the existing structure:
```
integrated_phd_seeker/
├── core.py              # Main integration logic
├── linkedin_scraper.py  # LinkedIn functionality (GPL-3.0)
├── academic_scraper.py  # Academic sources (GPL-3.0)
└── __init__.py         # Package imports

tests/
├── comprehensive_test_suite.py
├── integration_test_suite.py
├── master_test_runner.py
└── final_validation.py
```

## Testing Requirements

### Mandatory Tests
All contributions must include appropriate tests:

#### For Bug Fixes:
- Test that reproduces the bug
- Test that verifies the fix
- Regression tests if applicable

#### For New Features:
- Unit tests for new functions/classes
- Integration tests for end-to-end functionality
- Mock tests for external dependencies

### Running Tests
```bash
# Quick validation (required before PR)
python tests/final_validation.py

# Full test suite
python tests/master_test_runner.py

# Specific test modules
python tests/comprehensive_test_suite.py
python tests/integration_test_suite.py
```

### Test Coverage
- Maintain 90%+ coverage for new code
- Include edge cases and error conditions
- Test both success and failure scenarios

## Code Style

### Python Standards
- Follow PEP 8 style guide
- Use type hints where appropriate
- Write docstrings for all public functions
- Keep functions focused and small

### Code Formatting
```bash
# Format code with black
black integrated_phd_seeker/ tests/

# Check formatting
black --check integrated_phd_seeker/ tests/

# Type checking (optional but recommended)
mypy integrated_phd_seeker/
```

### Naming Conventions
- Classes: `PascalCase`
- Functions/Variables: `snake_case`
- Constants: `UPPER_CASE`
- Private methods: `_leading_underscore`

### Documentation Style
```python
def search_phd_positions(keywords: str, max_results: int = 100) -> List[Dict]:
    """
    Search for PhD positions using specified keywords.
    
    Args:
        keywords: Comma-separated search terms
        max_results: Maximum number of results to return
        
    Returns:
        List of dictionaries containing position information
        
    Raises:
        ValueError: If keywords are empty
        ConnectionError: If network request fails
    """
```

## Pull Request Process

### Before Submitting
1. **Test Everything**:
   ```bash
   python tests/final_validation.py
   python tests/master_test_runner.py
   ```

2. **Check Code Style**:
   ```bash
   black --check integrated_phd_seeker/ tests/
   ```

3. **Update Documentation**:
   - Update README if needed
   - Add docstrings for new functions
   - Update ATTRIBUTION.md for third-party code

### PR Template
Use this template for your pull request:

```markdown
## Description
Brief description of changes made.

## Type of Change
- [ ] Bug fix (non-breaking change that fixes an issue)
- [ ] New feature (non-breaking change that adds functionality)
- [ ] Breaking change (fix or feature causing existing functionality to change)
- [ ] Documentation update

## Testing
- [ ] All existing tests pass
- [ ] New tests added for new functionality
- [ ] Manual testing completed

## License Compliance
- [ ] No new third-party GPL-incompatible dependencies
- [ ] Proper attribution added if using external code
- [ ] Changes maintain GPL-3.0 compatibility

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
- [ ] Ready for review
```

### Review Process
1. Maintainers will review your PR
2. Feedback may be provided for improvements
3. Once approved, changes will be merged
4. Thank you for contributing!

## Issue Reporting

### Bug Reports
Include:
- Python version
- Operating system
- Steps to reproduce
- Expected vs actual behavior
- Error messages/logs
- Sample code if applicable

### Feature Requests
Include:
- Clear description of the feature
- Use case/motivation
- Proposed implementation approach
- Potential impact on existing functionality

### Issue Labels
- `bug`: Something isn't working
- `enhancement`: New feature request
- `documentation`: Documentation improvements
- `good first issue`: Good for newcomers
- `help wanted`: Community input needed
- `linkedin`: LinkedIn-specific issues
- `academic-sources`: Academic scraping issues

## Development Tips

### LinkedIn Development
- Test with real credentials carefully
- Respect LinkedIn's terms of service
- Use headless=False for debugging
- Be mindful of rate limits

### Academic Sources
- Test with multiple search terms
- Handle edge cases (no results, network errors)
- Maintain consistent data structure
- Respect website terms of service

### Testing Strategy
- Mock external API calls
- Test error conditions
- Use pytest fixtures for common setups
- Keep tests independent and isolated

## Community

### Getting Help
- Check existing issues and documentation
- Ask questions in GitHub Discussions
- Be specific about your problem
- Provide context and code examples

### Staying Updated
- Watch the repository for updates
- Follow the project roadmap
- Participate in discussions
- Help other contributors

---

Thank you for contributing to the academic community! 🎓

*Your contributions help PhD seekers worldwide find opportunities and advance their careers.*