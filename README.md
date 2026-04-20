# Merchant Risk Assessment Tool

This is a lightweight service that analyzes a merchant website for potential risks by extracting key elements, applying rule-based detection, and cross-checking with external reference data.

## Features

- **Website Element Extraction**: Scrapes title, description, text content, links, emails, phone numbers.
- **Rule-Based Risk Detection**: Identifies suspicious keywords, missing contact info, risky links.
- **External Correlation**: Checks domain against a reference list of known risky domains.
- **Risk Assessment**: Provides structured output with detected risks and overall rating.
- **REST API**: Exposes assessment via HTTP endpoint for easy integration.

## Requirements

- Python 3.14+
- Packages listed in `requirements.txt`

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### As a Script

Run the script directly with a URL:

```bash
python merchant_risk_assessment.py <website_url>
```

### As a Service

Start the Flask server:

```bash
python app.py
```

The service will run on `http://localhost:5000`.

Send a POST request to `/assess` with JSON payload:

```json
{
  "url": "https://example.com"
}
```

Example using curl:

```bash
curl -X POST http://localhost:5000/assess -H "Content-Type: application/json" -d '{"url": "https://example.com"}'
```

## Output

Returns a JSON object containing:

- `extracted_elements`: Scraped data from the website.
- `risk_assessments`: List of detected risks with details.
- `overall_merchant_risk_rating`: Low, Medium, or High.

## Notes

- External correlation uses a simulated reference database. In production, integrate with real APIs (e.g., Google Safe Browsing, complaint databases).
- The tool respects robots.txt and is for educational/demonstration purposes only.