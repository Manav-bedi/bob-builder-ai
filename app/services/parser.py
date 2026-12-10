import re

NUMBERS = {'one':1,'two':2,'three':3,'four':4,'five':5,'six':6}

def parse(text):
    s = text.lower().replace('×','x')
    for name, value in NUMBERS.items():
        s = re.sub(r'\b'+name+r'\b', str(value), s)
    data, notes = {}, []
    m = re.search(r'\b(\d+(?:\.\d+)?)\s*(?:ft|feet)?\s*(?:x|by)\s*(\d+(?:\.\d+)?)\s*(?:ft|feet)?\b', s)
    if m:
        if re.search(r'\b(?:metres?|meters?|sqm)\b|\d\s*m\b',s):
            notes.append('Metric units are not supported; enter plot dimensions in feet.')
        else: data.update(width=float(m[1]),depth=float(m[2]))
    for field, pattern in [('bedrooms',r'\b(\d+)\s*(?:bhk|bed\s*rooms?|beds?)\b'),('bathrooms',r'\b(\d+)\s*(?:bath\s*rooms?|baths?|toilets?)\b'),('floors',r'\b(\d+)\s*(?:storeys?|stories|floors?)\b')]:
        m = re.search(pattern,s)
        if m: data[field]=int(m[1])
    if 'parking' in s: data['parking']=not bool(re.search(r'\b(?:no|without)\s+(?:car\s+)?parking\b',s))
    m = re.search(r'\b(\d+(?:\.\d+)?)\s*(lakh[s]?|lac[s]?|crore[s]?)\b',s)
    if m: data['budget']=float(m[1])*(1e7 if m[2].startswith('crore') else 1e5)
    m = re.search(r'\b(?:in|at)\s+(rishikesh|dehradun|delhi|gurgaon|bengaluru|mumbai|noida|haridwar)\b',s)
    if m: data['location']=m[1].title()
    if 'budget mode' in s: data['mode']='budget'
    if 'family mode' in s: data['mode']='family'
    if not data: notes.append('No supported fields detected. Use the form to enter requirements.')
    if data.get('floors',1)!=1: notes.append('Multi-floor layouts are not supported in v0.1.0. Review the form before generating.')
    notes.append('Rule-based extraction only; review extracted fields. Unrecognized requirements are not applied.')
    return {'fields':data,'notes':notes,'engine':'regex-nlp-v1'}
