# Quick Start Guide

## Installation

1. **Clone and setup**:
   ```bash
   git clone https://github.com/yourusername/integrated-phd-seeker.git
   cd integrated-phd-seeker
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Optional: LinkedIn setup**:
   Create a `linkedin_user_pass` file:
   ```
   your.email@example.com
   your_password
   ```

## Basic Usage

### Command Line Interface
```bash
python phd_seeker.py
```

### Programmatic Usage
```python
import asyncio
from integrated_phd_seeker import IntegratedPhDSeeker

# Basic search
seeker = IntegratedPhDSeeker(
    keywords="machine learning, bioinformatics",
    countries="germany, netherlands, switzerland",
    max_pages=3
)

results = asyncio.run(seeker.run_search())
print(f"Found {len(results)} positions")
```

### With LinkedIn
```python
seeker = IntegratedPhDSeeker(
    keywords="computational biology",
    linkedin_email="your.email@example.com",
    linkedin_password="your_password",
    countries="united states, canada",
    use_linkedin=True
)

results = asyncio.run(seeker.run_search())
seeker.save_results(results, "my_phd_search")
```

## Examples

Run the comprehensive example:
```bash
python examples/comprehensive_example.py
```

## Testing

Quick validation:
```bash
python tests/final_validation.py
```

Full test suite:
```bash
python tests/master_test_runner.py
```

## Output

Results are saved as CSV and Excel files with columns:
- `title`: Position title
- `company`: Company/Institution
- `country`: Country
- `location`: Specific location
- `date`: Application deadline/posting date
- `source`: Platform (LinkedIn, scholarshipdb, findaphd)
- `link`: Direct URL to application

## Tips

1. **Keywords**: Use specific terms like "computational biology", "machine learning", "bioinformatics"
2. **Countries**: Filter by target countries to reduce noise
3. **LinkedIn**: Use responsibly and respect rate limits
4. **Testing**: Run validation before important searches