# Web Scraping Script - Production-Ready Version

## Improvements Made

### 1. **Proper Error Handling**
   - Added specific exception handling for `TimeoutException`, `NoSuchElementException`, and `WebDriverException`
   - Replaced bare `except:` clauses with specific exceptions
   - Added `finally` block to ensure WebDriver cleanup

### 2. **Logging System**
   - Replaced all `print()` statements with proper logging
   - Logs are saved to `web_scraping.log` file and displayed in console
   - Different log levels (INFO, WARNING, ERROR) for better debugging

### 3. **Resource Management**
   - WebDriver is guaranteed to close via `finally` block
   - Proper initialization and cleanup of resources
   - Handles errors during driver cleanup

### 4. **Configuration Management**
   - Centralized configuration in `CONFIG` dictionary
   - Easy to modify timeouts and settings
   - Configurable output directory

### 5. **Code Organization**
   - Refactored into well-defined functions:
     - `setup_chrome_options()` - Configure browser options
     - `init_driver()` - Initialize WebDriver with error handling
     - `ensure_output_directory()` - Create output directory
     - `scrape_jobs()` - Main scraping logic
     - `export_to_excel()` - Handle data export
     - `main()` - Entry point with proper exit codes
   - Added docstrings to all functions

### 6. **Enhanced Browser Configuration**
   - Added user agent to avoid detection
   - Additional Chrome stability options
   - Configurable headless mode
   - Page load timeout and implicit wait configured

### 7. **Data Quality**
   - Added `.strip()` to all extracted text to remove whitespace
   - Validation checks for empty strings
   - Added timestamp to each scraped job
   - Organized output in `output/` directory

### 8. **Better User Experience**
   - Clear progress indicators
   - Informative error messages
   - Proper exit codes (0 for success, 1 for failure)
   - Handles Ctrl+C gracefully

### 9. **Excel Export Safety**
   - Checks for `openpyxl` installation
   - Handles permission errors
   - Creates output directory if missing
   - Validates data before export

### 10. **Production Features**
   - Script can be imported as a module
   - Proper `if __name__ == "__main__"` guard
   - Returns exit codes for shell integration
   - Detailed logging for debugging

## Requirements

```
selenium
webdriver-manager
pandas
openpyxl
```

Install with:
```bash
pip install selenium webdriver-manager pandas openpyxl
```

## Usage

Run the script:
```bash
python web_scraping.py
```

Output:
- Excel file: `output/all_job_listings_YYYYMMDD_HHMMSS.xlsx`
- Log file: `web_scraping.log`

## Configuration

Modify the `CONFIG` dictionary to change settings:
```python
CONFIG = {
    'page_load_timeout': 10,      # Maximum time to wait for page load
    'element_wait_timeout': 10,   # Maximum time to wait for elements
    'implicit_wait': 3,           # Default wait time for element operations
    'output_dir': 'output'        # Directory for output files
}
```

Enable headless mode in `main()`:
```python
driver = init_driver(headless=True)
```

## Error Handling

The script handles:
- Network timeouts
- Missing elements
- WebDriver crashes
- File permission errors
- Missing dependencies
- User interruption (Ctrl+C)

All errors are logged with timestamps and error messages.
