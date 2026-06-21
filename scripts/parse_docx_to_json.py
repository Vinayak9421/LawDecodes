import os
import re
import json
import docx

KB_DIR = "d:/ALL_FOLDERS/LAWDECODES/LawDecodes/knowledge_base/clause_kb/CLAUSE KB"
OUTPUT_FILE = "d:/ALL_FOLDERS/LAWDECODES/LawDecodes/knowledge_base/clause_kb/clause_generator_kb.json"

keywords_map = {
    "terminate": (["terminate", "termination", "end"], {"terminate": "Indian Contract Act, 1872", "termination": "Indian Contract Act, 1872", "end": "Indian Contract Act, 1872"}),
    "confidential": (["confidential", "confidentiality", "secret", "ndas"], {"confidential": "Indian Penal Code, 1860", "confidentiality": "Trade Secrets Protection Act", "ndas": "Indian Contract Act, 1872"}),
    "salary": (["salary", "compensation", "payment", "cost"], {"salary": "Payment of Wages Act, 1936", "payment": "Payment of Wages Act, 1936", "cost": "Income-tax Act, 1961"}),
    "leave": (["leave", "holiday"], {"leave": "National and Festival Holidays Act"}),
    "ip": (["ip", "intellectual property", "invention", "copyright", "patent"], {"ip": "Patents Act, 1970", "intellectual property": "Patents Act, 1970", "copyright": "Copyright Act, 1957", "patent": "Patents Act, 1970"}),
    "compete": (["compete", "competing"], {"compete": "Indian Contract Act, 1872", "competing": "Indian Contract Act, 1872"}),
    "solicit": (["solicit", "solicitation"], {"solicit": "Indian Contract Act, 1872", "solicitation": "Indian Contract Act, 1872"}),
    "dispute": (["dispute", "arbitration"], {"dispute": "Arbitration and Conciliation Act, 1996", "arbitration": "Arbitration and Conciliation Act, 1996"}),
    "posh": (["posh", "harassment"], {"posh": "Sexual Harassment of Women At Workplace Act, 2013", "harassment": "Sexual Harassment of Women At Workplace Act, 2013"}),
    "maternity": (["maternity", "pregnancy"], {"maternity": "Maternity Benefit Act 1961", "pregnancy": "Maternity Benefit Act 1961"}),
    "appraisal": (["appraisal", "performance"], {"appraisal": "Industrial Disputes Act, 1947", "performance": "Industrial Disputes Act, 1947"}),
    "disciplinary": (["disciplinary", "misconduct"], {"disciplinary": "Industrial Employment (Standing Orders) Act, 1946", "misconduct": "Industrial Employment (Standing Orders) Act, 1946"}),
    "esop": (["esop", "equity", "vesting"], {"esop": "Companies Act, 2013", "equity": "Companies Act, 2013", "vesting": "Companies Act, 2013"}),
    "probation": (["probation", "confirmation"], {"probation": "Industrial Employment (Standing Orders) Act, 1946", "confirmation": "Industrial Employment (Standing Orders) Act, 1946"})
}

def get_tags(clause_name):
    # simple substring match
    kws = []
    acts = {}
    lower_name = clause_name.lower()
    for key, (kw_list, act_map) in keywords_map.items():
        if key in lower_name:
            kws.extend(kw_list)
            acts.update(act_map)
            
    # Default tags if nothing matched
    if not kws:
        kws = ["employment", "applicable law", "contract"]
        acts = {"employment": "Industrial Disputes Act, 1947", "applicable law": "Indian Contract Act, 1872", "contract": "Indian Contract Act, 1872"}
    return list(set(kws)), acts

contracts = []

for filename in os.listdir(KB_DIR):
    if not filename.endswith('.docx') or filename.startswith('~$'):
        continue
    filepath = os.path.join(KB_DIR, filename)
    doc = docx.Document(filepath)
    
    current_clause_name = None
    current_clause_number = None
    current_variation = None
    current_variation_text = []
    
    clauses = []
    
    def save_variation():
        if current_clause_name and current_variation and current_variation_text:
            # find a digit representing variation number
            var_num_match = re.search(r'\d+', current_variation)
            var_num = var_num_match.group() if var_num_match else str(len(clauses[-1]['variations']) + 1 if clauses else 1)
            
            # create clause entry if it hasn't been appended yet for this sequence
            if len(clauses) == 0 or clauses[-1]['clause_name'] != current_clause_name:
                kws, acts = get_tags(current_clause_name)
                c_num = current_clause_number if current_clause_number else str(len(clauses)+1)
                clauses.append({
                    "clause": c_num,
                    "clause_name": current_clause_name,
                    "variations": {},
                    "keywords": kws,
                    "legal_acts": acts
                })
            
            # append variation content
            clauses[-1]['variations'][var_num] = '\n'.join(current_variation_text).strip()

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            # occasionally we might want to preserve double-line breaks inside a variation, but usually skip empty
            if current_variation is not None and current_variation_text and current_variation_text[-1] != "":
               # current_variation_text.append("")
                pass
            continue
            
        lower_text = text.lower()
        
        # Check if it's a variation indicator
        if lower_text.startswith("variation ") or lower_text.startswith("version ") or lower_text.startswith("option "):
            save_variation()
            current_variation = text
            current_variation_text = []
            
        # Check if it's a clause heading (like "1) Appraisal" or "Clause 1. Purpose")
        elif re.match(r'^\d+[\)\.]\s+', text) or re.match(r'Clause\s+\d+[:\.]?', text, re.IGNORECASE):
            save_variation()
            m = re.match(r'^(\d+)[\)\.]\s+', text)
            if m:
                current_clause_number = m.group(1)
            else:
                m2 = re.search(r'\d+', text)
                current_clause_number = m2.group() if m2 else str(len(clauses)+1)
            
            current_clause_name = text
            current_variation = None
            current_variation_text = []
            
        else:
            # Accumulate text into current variation
            if current_variation is not None:
                current_variation_text.append(text)
                
    save_variation()
    
    if clauses:
        contracts.append({
            "file_name": filename,
            "clauses": clauses
        })

output_data = {"contracts": contracts}
with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"Generated successfully: {OUTPUT_FILE}")
print(f"Total documents processed: {len(contracts)}")
