import re

filepath = 'c:/Users/Sangeeta/Downloads/KNOWLEDGE BASE/KNOWLEDGE BASE/corporate_law_kb/builder.html'
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Replace UI template options
ui_new = """<div class="template-options" id="templatesSection">
                    <div class="t-card" data-key="offer" onclick="loadTemplate(this, 'offer')">
                        <i class="ri-mail-send-line" style="color: #1e3a8a;"></i>
                        <span>Offer Letter</span>
                    </div>
                    <div class="t-card" data-key="nda" onclick="loadTemplate(this, 'nda')">
                        <i class="ri-shield-keyhole-line" style="color: #d97706;"></i>
                        <span>Mutual NDA</span>
                    </div>
                    <div class="t-card" data-key="joining" onclick="loadTemplate(this, 'joining')">
                        <i class="ri-user-add-line" style="color: #10b981;"></i>
                        <span>Joining Letter</span>
                    </div>
                    <div class="t-card" data-key="employment" onclick="loadTemplate(this, 'employment')">
                        <i class="ri-briefcase-4-line" style="color: #8b5cf6;"></i>
                        <span>Emp. Contract</span>
                    </div>
                    <div class="t-card" data-key="posh" onclick="loadTemplate(this, 'posh')">
                        <i class="ri-women-line" style="color: #e11d48;"></i>
                        <span>POSH Policy</span>
                    </div>
                    <div class="t-card" data-key="coc" onclick="loadTemplate(this, 'coc')">
                        <i class="ri-book-read-line" style="color: #0d9488;"></i>
                        <span>Code of Conduct</span>
                    </div>
                    <div class="t-card" data-key="leave" onclick="loadTemplate(this, 'leave')">
                        <i class="ri-calendar-event-line" style="color: #3b82f6;"></i>
                        <span>Leave Policy</span>
                    </div>
                </div>"""

# Ensure we just replace the exact block
content = re.sub(
    r'<div class="template-options" id="templatesSection">.*?</div>\s*<div class="section-title"',
    ui_new + '\n\n                <div class="section-title"',
    content,
    flags=re.DOTALL
)

# 2. Replace templates variable
templates_new = """const templates = {
            offer: {
                title: "Offer Letter",
                showParty2Signature: true,
                fields: [
                    { id: 'candidate', label: 'Candidate Name', type: 'text', placeholder: 'e.g. Rahul Kumar' },
                    { id: 'role', label: 'Position Offered', type: 'text', placeholder: 'e.g. Software Engineer' },
                    { id: 'salary', label: 'Annual CTC (₹)', type: 'text', placeholder: 'e.g. 12,00,000' },
                    { id: 'join_date', label: 'Date of Joining', type: 'text', placeholder: 'e.g. 01 April 2026' }
                ],
                content: (d) => `
                    <h3>OFFER OF EMPLOYMENT</h3>
                    <p>Date: <strong>${new Date().toLocaleDateString()}</strong></p>
                    <p>To,<br><strong><span class="highlight">${d.candidate || '[Candidate Name]'}</span></strong></p>
                    
                    <p>Subject: Offer of Employment with <strong><span class="highlight">${d.company_name || '[Company Name]'}</span></strong></p>

                    <p>Dear <strong><span class="highlight">${d.candidate || '[Candidate Name]'}</span></strong>,</p>
                    <p>We are pleased to offer you the position of <strong><span class="highlight">${d.role || '[Position]'}</span></strong> at <strong><span class="highlight">${d.company_name || '[Company Name]'}</span></strong>. We believe your skills and experience will be a valuable asset to our company.</p>

                    <h4>1. Remuneration</h4>
                    <p>Your annual Cost to Company (CTC) will be <strong>₹ <span class="highlight">${d.salary || 'XX,XX,XXX'}</span></strong>, subject to statutory deductions as per Indian laws.</p>

                    <h4>2. Date of Joining</h4>
                    <p>You are expected to join on or before <strong><span class="highlight">${d.join_date || '[Date]'}</span></strong>.</p>

                    <h4>3. Terms and Conditions</h4>
                    <p>This offer is subject to a background check and verification of your credentials. A detailed appointment letter will be issued upon your joining.</p>
                `
            },
            nda: {
                title: "Mutual NDA",
                showParty2Signature: true,
                fields: [
                    { id: 'party_b', label: 'Second Party Name', type: 'text', placeholder: 'e.g. ABC Technologies Pvt Ltd' },
                    { id: 'purpose', label: 'Purpose', type: 'text', placeholder: 'e.g. IT Services Evaluation' },
                    { id: 'state', label: 'Jurisdiction', type: 'select', options: ['Maharashtra', 'Delhi', 'Karnataka', 'Tamil Nadu'] }
                ],
                content: (d) => `
                    <h3>MUTUAL NON-DISCLOSURE AGREEMENT</h3>
                    <p>This Agreement is made on <strong>${new Date().toLocaleDateString()}</strong> by and between <strong><span class="highlight">${d.company_name || '[Company Name]'}</span></strong> and <strong><span class="highlight">${d.party_b || '[Second Party]'}</span></strong>.</p>
                    <h4>1. Objective</h4>
                    <p>Parties are exploring a business relationship regarding <strong><span class="highlight">${d.purpose || '[Purpose]'}</span></strong>, requiring disclosure of Confidential Information.</p>
                    <h4>2. Confidentiality</h4>
                    <p>Both parties agree to protect and not disclose the shared Confidential Information to any unauthorized third party.</p>
                    <h4>3. Jurisdiction</h4>
                    <p>Governed by laws of India, subject to courts in <strong><span class="highlight">${d.state || 'Maharashtra'}</span></strong>.</p>
                `
            },
            joining: {
                title: "Joining Letter",
                showParty2Signature: true,
                fields: [
                    { id: 'employee', label: 'Employee Name', type: 'text', placeholder: 'e.g. Sneha Gupta' },
                    { id: 'emp_id', label: 'Employee ID', type: 'text', placeholder: 'e.g. EMP-001' },
                    { id: 'department', label: 'Department', type: 'text', placeholder: 'e.g. Engineering' }
                ],
                content: (d) => `
                    <h3>JOINING LETTER</h3>
                    <p>Date: <strong>${new Date().toLocaleDateString()}</strong></p>
                    <p>To,<br>The HR Manager,<br><strong><span class="highlight">${d.company_name || '[Company Name]'}</span></strong></p>
                    
                    <p>Subject: Joining Report</p>

                    <p>Dear Sir/Madam,</p>
                    <p>With reference to your offer letter, I, <strong><span class="highlight">${d.employee || '[Employee Name]'}</span></strong>, confirm my joining in the position of _________ within the <strong><span class="highlight">${d.department || '[Department]'}</span></strong> department, effective today.</p>
                    
                    <p>My assigned Employee ID is <strong><span class="highlight">${d.emp_id || '[EMP ID]'}</span></strong>.</p>
                    <p>I assure you of my best efforts towards the growth of the organization.</p>
                `
            },
            employment: {
                title: "Employment Contract",
                showParty2Signature: true,
                fields: [
                    { id: 'emp_name', label: 'Employee Name', type: 'text', placeholder: 'e.g. Amit Verma' },
                    { id: 'role', label: 'Role', type: 'text', placeholder: 'e.g. Operations Manager' },
                    { id: 'notice', label: 'Notice Period (Months)', type: 'select', options: ['1 Month', '2 Months', '3 Months'] },
                    { id: 'probation', label: 'Probation Period (Months)', type: 'text', placeholder: 'e.g. 6' }
                ],
                content: (d) => `
                    <h3>EMPLOYMENT AGREEMENT</h3>
                    <p>This Agreement is executed by <strong><span class="highlight">${d.company_name || '[Company]'}</span></strong> and <strong><span class="highlight">${d.emp_name || '[Employee]'}</span></strong>.</p>
                    
                    <h4>1. Appointment</h4>
                    <p>The Employee is appointed as <strong><span class="highlight">${d.role || '[Role]'}</span></strong>.</p>
                    
                    <h4>2. Probation</h4>
                    <p>The Employee will be on probation for <strong><span class="highlight">${d.probation || '6'}</span> months</strong>.</p>
                    
                    <h4>3. Termination and Notice Period</h4>
                    <p>Either party may terminate this agreement by providing <strong><span class="highlight">${d.notice || '1 Month'}</span></strong> written notice or salary in lieu thereof.</p>
                `
            },
            posh: {
                title: "POSH Policy",
                showParty2Signature: false,
                fields: [
                    { id: 'icc_head', label: 'ICC Presiding Officer', type: 'text', placeholder: 'e.g. Priya Sharma' },
                    { id: 'email', label: 'Grievance Email', type: 'text', placeholder: 'e.g. posh@company.com' }
                ],
                content: (d) => `
                    <h3>PREVENTION OF SEXUAL HARASSMENT (POSH) POLICY</h3>
                    <p><strong><span class="highlight">${d.company_name || '[Company Name]'}</span></strong> is committed to providing a safe, secure, and harassment-free work environment under the terms of the Sexual Harassment of Women at Workplace (Prevention, Prohibition and Redressal) Act, 2013.</p>

                    <h4>1. Scope</h4>
                    <p>This policy applies to all employees, contractors, and visitors across all company premises.</p>

                    <h4>2. Internal Complaints Committee (ICC)</h4>
                    <p>The ICC is headed by <strong><span class="highlight">${d.icc_head || '[ICC Head]'}</span></strong>. Any grievances must be reported to <strong><span class="highlight">${d.email || '[Email]'}</span></strong>.</p>

                    <h4>3. Redressal Mechanism</h4>
                    <p>The ICC shall investigate all complaints confidentially and fairly, aiming to complete inquiries within 90 days as mandated by law.</p>
                `
            },
            coc: {
                title: "Code of Conduct",
                showParty2Signature: false,
                fields: [
                    { id: 'hr_head', label: 'HR Head Name', type: 'text', placeholder: 'e.g. Vikram Singh' },
                    { id: 'gifts', label: 'Gift Limit (₹)', type: 'text', placeholder: 'e.g. 2000' }
                ],
                content: (d) => `
                    <h3>CODE OF CONDUCT</h3>
                    <p>This Code outlines the ethical standards for all employees of <strong><span class="highlight">${d.company_name || '[Company]'}</span></strong>.</p>

                    <h4>1. Professional Integrity</h4>
                    <p>Employees must conduct company business with honesty and high ethical standards.</p>

                    <h4>2. Conflict of Interest</h4>
                    <p>Employees must not engage in external businesses or accept gifts exceeding <strong>₹ <span class="highlight">${d.gifts || '2000'}</span></strong> from clients or vendors without approval from <strong><span class="highlight">${d.hr_head || '[HR Head]'}</span></strong>.</p>

                    <h4>3. Asset Protection</h4>
                    <p>Company assets, including intellectual property and hardware, must be used solely for legitimate business purposes.</p>
                `
            },
            leave: {
                title: "Leave Policy",
                showParty2Signature: false,
                fields: [
                    { id: 'casual', label: 'Casual Leaves (Annual)', type: 'text', placeholder: 'e.g. 12' },
                    { id: 'earned', label: 'Earned Leaves (Annual)', type: 'text', placeholder: 'e.g. 15' },
                    { id: 'sick', label: 'Sick Leaves (Annual)', type: 'text', placeholder: 'e.g. 12' }
                ],
                content: (d) => `
                    <h3>LEAVE AND ATTENDANCE POLICY</h3>
                    <p>This policy governs the leave entitlements for employees at <strong><span class="highlight">${d.company_name || '[Company Name]'}</span></strong>.</p>

                    <h4>1. Leave Categories</h4>
                    <ul>
                        <li><strong>Casual Leave (CL):</strong> <span class="highlight">${d.casual || '12'}</span> days per year.</li>
                        <li><strong>Earned Leave (EL):</strong> <span class="highlight">${d.earned || '15'}</span> days per year.</li>
                        <li><strong>Sick Leave (SL):</strong> <span class="highlight">${d.sick || '12'}</span> days per year.</li>
                    </ul>

                    <h4>2. Leave Approval</h4>
                    <p>All leaves, barring emergencies, must be applied for in advance and approved by the reporting manager.</p>

                    <h4>3. Carry Forward</h4>
                    <p>Only Earned Leaves can be carried forward to the next calendar year, subject to a maximum cap defined by HR.</p>
                `
            }
        };"""

content = re.sub(
    r'const templates = \{.*?\n        \};',
    templates_new,
    content,
    flags=re.DOTALL
)

# 3. Replace autoFillDemo logic
autofill_new = """const data = {
                'offer': { company_name: 'TechNova Solutions India Pvt Ltd', candidate: 'Neeraj Sharma', role: 'Senior Frontend Developer', salary: '18,50,000', join_date: '15 May 2026' },
                'nda': { company_name: 'TechNova Solutions India Pvt Ltd', party_b: 'DataSync Corp Pvt Ltd', purpose: 'API Integration Testing', state: 'Delhi' },
                'joining': { company_name: 'TechNova Solutions India Pvt Ltd', employee: 'Neeraj Sharma', emp_id: 'TN-0492', department: 'Engineering' },
                'employment': { company_name: 'TechNova Solutions India Pvt Ltd', emp_name: 'Neeraj Sharma', role: 'Senior Frontend Developer', notice: '2 Months', probation: '3' },
                'posh': { company_name: 'TechNova Solutions India Pvt Ltd', icc_head: 'Ms. Anjali Desai', email: 'icc-reports@technova.in' },
                'coc': { company_name: 'TechNova Solutions India Pvt Ltd', hr_head: 'Mr. Rohan Kulkarni', gifts: '5000' },
                'leave': { company_name: 'TechNova Solutions India Pvt Ltd', casual: '10', earned: '18', sick: '12' }
            }[currentKey];"""

content = re.sub(
    r"const data = \{.*?\}\[currentKey\];",
    autofill_new,
    content,
    flags=re.DOTALL
)

# 4. update currentKey initial value
content = re.sub(r"let currentKey = 'nda';", "let currentKey = 'offer';", content)
content = re.sub(r"renderForm\('nda'\);", "renderForm('offer');", content)
content = re.sub(
    r"document\.querySelector\('\.t-card\[data-key=\"nda\"\]'\)\.classList\.add\('active'\);",
    "document.querySelector('.t-card[data-key=\"offer\"]').classList.add('active');",
    content
)

# 5. sig2 logic update for new fields
content = re.sub(
    r"if \(field\.id === 'party_b' \|\| field\.id === 'emp_name' \|\| field\.id === 'founder2' \|\| field\.id === 'purchaser' \|\| field\.id === 'investor'\) \{",
    "if (field.id === 'party_b' || field.id === 'emp_name' || field.id === 'candidate' || field.id === 'employee') {",
    content
)

content = re.sub(
    r"if \(data\.party_b \|\| data\.emp_name \|\| data\.founder2 \|\| data\.purchaser \|\| data\.investor\) \{[\s\S]*?\}",
    "if (data.party_b || data.emp_name || data.candidate || data.employee) { const sig2 = document.getElementById('sigParty2Name'); if (sig2) sig2.innerText = data.party_b || data.emp_name || data.candidate || data.employee; }",
    content
)


with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)
