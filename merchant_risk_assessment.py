import requests
from bs4 import BeautifulSoup
import re
import json
import sys

def extract_website_elements(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'lxml')
        
        # Title
        title = soup.title.string if soup.title else ""
        
        # Meta description
        meta_desc = ""
        meta = soup.find('meta', attrs={'name': 'description'})
        if meta:
            meta_desc = meta.get('content', '')
        
        # Text content
        text = soup.get_text()
        # Clean text
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Links
        links = [a.get('href') for a in soup.find_all('a', href=True)]
        
        # Emails
        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        
        # Phone numbers (simple regex)
        phones = re.findall(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', text)
        
        # Domain
        domain = re.search(r'https?://([^/]+)', url).group(1) if re.search(r'https?://([^/]+)', url) else url
        
        return {
            'title': title,
            'meta_description': meta_desc,
            'text': text,
            'links': links,
            'emails': list(set(emails)),
            'phones': list(set(phones)),
            'domain': domain
        }
    except Exception as e:
        return {'error': str(e)}

def detect_risky_elements(elements):
    risks = []
    
    # Rule 1: Suspicious keywords in text
    suspicious_keywords = ['guaranteed', 'risk-free', 'free money', 'no investment', 'scam', 'fraud', 'hack', 'crack']
    found_keywords = [kw for kw in suspicious_keywords if kw.lower() in elements['text'].lower()]
    if found_keywords:
        risks.append({
            'detected_element': f"Keywords: {', '.join(found_keywords)}",
            'matched_external_evidence': 'N/A',
            'rule_triggered': 'Suspicious keywords in content',
            'risk_category': 'Content Risk',
            'severity': 'Medium',
            'rationale': 'Presence of high-risk keywords that may indicate fraudulent claims'
        })
    
    # Rule 2: No contact information
    if not elements['emails'] and not elements['phones']:
        risks.append({
            'detected_element': 'No contact info',
            'matched_external_evidence': 'N/A',
            'rule_triggered': 'Missing contact information',
            'risk_category': 'Transparency Risk',
            'severity': 'Low',
            'rationale': 'Lack of verifiable contact details increases risk'
        })
    
    # Rule 3: External links to suspicious domains
    suspicious_domains = ['bit.ly', 'tinyurl.com', 'paypal.me', 'cashapp.com']  # example
    risky_links = [link for link in elements['links'] if any(sd in link for sd in suspicious_domains)]
    if risky_links:
        risks.append({
            'detected_element': f"Links: {', '.join(risky_links[:3])}",  # limit
            'matched_external_evidence': 'N/A',
            'rule_triggered': 'Links to potentially risky domains',
            'risk_category': 'Link Risk',
            'severity': 'High',
            'rationale': 'Links to domains associated with scams or redirects'
        })
    
    return risks

def external_correlation(domain):
    # Simulated external data: list of known risky domains (in real scenario, this would be from a database or API)
    known_risky_domains = ['scamdomain.com', 'fraudsite.net', 'badmerchant.org']  # example list
    if domain.lower() in known_risky_domains:
        return {
            'matched_external_evidence': f"Domain {domain} found in known risky domains list",
            'details': ['Matched against internal reference database']
        }
    else:
        return {'matched_external_evidence': 'No matches in reference data'}

def assess_overall_risk(risks, external):
    severity_scores = {'Low': 1, 'Medium': 2, 'High': 3}
    total_score = sum(severity_scores.get(r['severity'], 0) for r in risks)
    if 'found in known risky domains' in external['matched_external_evidence']:
        total_score += 3  # high for external match
    
    if total_score >= 5:
        rating = 'High'
    elif total_score >= 3:
        rating = 'Medium'
    else:
        rating = 'Low'
    
    return rating

def main(url):
    elements = extract_website_elements(url)
    if 'error' in elements:
        print(json.dumps({'error': elements['error']}, indent=2))
        return
    
    risks = detect_risky_elements(elements)
    external = external_correlation(elements['domain'])
    
    # Add external to risks if found
    if 'found in known risky domains' in external['matched_external_evidence']:
        risks.append({
            'detected_element': f"Domain: {elements['domain']}",
            'matched_external_evidence': external['matched_external_evidence'],
            'rule_triggered': 'External correlation with reference data',
            'risk_category': 'Reputation Risk',
            'severity': 'High',
            'rationale': 'Domain matched against known risky domains'
        })
    
    overall_rating = assess_overall_risk(risks, external)
    
    output = {
        'extracted_elements': elements,
        'risk_assessments': risks,
        'overall_merchant_risk_rating': overall_rating
    }
    
    print(json.dumps(output, indent=2))

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python merchant_risk_assessment.py <url>")
        sys.exit(1)
    url = sys.argv[1]
    main(url)