from flask import Flask, request, jsonify
from merchant_risk_assessment import extract_website_elements, detect_risky_elements, external_correlation, assess_overall_risk

app = Flask(__name__)

@app.route('/assess', methods=['POST'])
def assess_risk():
    data = request.get_json()
    url = data.get('url')
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    elements = extract_website_elements(url)
    if 'error' in elements:
        return jsonify({'error': elements['error']}), 500
    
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
    
    return jsonify(output)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)