import re
import os

filepath = r"c:\Users\Sangeeta\Downloads\KNOWLEDGE BASE\KNOWLEDGE BASE\corporate_law_kb\builder.html"

with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update CSS for lists
new_css = """        .doc-body ul, .doc-body ol {
            margin-left: 20px;
            margin-bottom: 16px;
        }

        .doc-body li {
            margin-bottom: 8px;
            text-align: justify;
        }

        .doc-body .clause-number {
            font-weight: 700;
            margin-right: 5px;
        }"""

content = re.sub(r'\.doc-body ul \{[\s\S]*?\}', new_css, content, count=1)

# 2. Update Templates Object
new_templates = """        const templates = {
            offer: {
                title: "Offer Letter",
                showParty2Signature: true,
                fields: [
                    { id: 'candidate', label: 'Candidate Name', type: 'text', placeholder: 'e.g. Rahul Kumar' },
                    { id: 'role', label: 'Position Offered', type: 'text', placeholder: 'e.g. Software Engineer' },
                    { id: 'salary', label: 'Annual CTC (₹)', type: 'text', placeholder: 'e.g. 12,00,000' },
                    { id: 'join_date', label: 'Date of Joining', type: 'text', placeholder: 'e.g. 01 April 2026' },
                    { id: 'probation', label: 'Probation (Months)', type: 'text', placeholder: 'e.g. 6' },
                    { id: 'city', label: 'City of Employment', type: 'text', placeholder: 'e.g. Mumbai' }
                ],
                content: (d) => `
                    <h3>OFFER OF EMPLOYMENT</h3>
                    <p>Date: <strong>${new Date().toLocaleDateString('en-IN')}</strong></p>
                    <p>To,<br><strong><span class="highlight">${d.candidate || '[Candidate Name]'}</span></strong></p>
                    
                    <p>Subject: Offer of Employment with <strong><span class="highlight">${d.company_name || '[Company Name]'}</span></strong></p>

                    <p>Dear <strong><span class="highlight">${d.candidate || '[Candidate Name]'}</span></strong>,</p>
                    <p>We are pleased to offer you the position of <strong><span class="highlight">${d.role || '[Position]'}</span></strong> at <strong><span class="highlight">${d.company_name || '[Company Name]'}</span></strong>. The terms of this offer are strictly compliant with the applicable laws of India.</p>

                    <ol>
                        <li><span class="clause-number">Remuneration:</span> Your annual Cost to Company (CTC) will be <strong>₹ <span class="highlight">${d.salary || 'XX,XX,XXX'}</span></strong>. This is subject to Tax Deducted at Source (TDS) under the <em>Income Tax Act, 1961</em>. Applicable statutory deductions including Employees' Provident Fund (EPF), ESI, and Professional Tax will be made as mandated by the Government of India.</li>
                        <li><span class="clause-number">Probation:</span> You will be on probation for a period of <strong><span class="highlight">${d.probation || '6'}</span> months</strong> from your Date of Joining.</li>
                        <li><span class="clause-number">Duties and Compliance:</span> You are required to perform your duties earnestly and comply with the <em>Companies Act, 2013</em> and all internal company policies.</li>
                        <li><span class="clause-number">Working Hours:</span> Your working hours and public holidays will be governed by the respective <em>State Shops and Establishments Act</em> applicable to your location.</li>
                        <li><span class="clause-number">Confidentiality:</span> You are strictly bound by confidentiality and reasonable security practices as prescribed under the <em>Information Technology Act, 2000</em>.</li>
                        <li><span class="clause-number">Termination:</span> During probation, this offer can be terminated with 15 days' notice. Post-confirmation, it requires 30 days' written notice.</li>
                        <li><span class="clause-number">Intellectual Property:</span> All intellectual property created by you during the course of employment shall be assigned exclusively to the Company under the provisions of the <em>Copyright Act, 1957</em> and the <em>Patents Act, 1970</em>.</li>
                        <li><span class="clause-number">Non-Solicitation:</span> Post-termination, you shall not solicit the company's employees or clients for a period of 12 months.</li>
                        <li><span class="clause-number">Governing Law:</span> This Offer Letter shall be governed by and construed in accordance with the laws of India.</li>
                        <li><span class="clause-number">Jurisdiction:</span> Any disputes arising shall be subject to the exclusive jurisdiction of the courts in <strong><span class="highlight">${d.city || '[City]'}</span></strong>.</li>
                    </ol>
                    <p>Please formalize your acceptance by signing this letter and returning a copy to us prior to your joining date of <strong><span class="highlight">${d.join_date || '[Date]'}</span></strong>.</p>
                `
            },
            nda: {
                title: "Mutual NDA",
                showParty2Signature: true,
                fields: [
                    { id: 'party_b', label: 'Second Party Name', type: 'text', placeholder: 'e.g. ABC Technologies Pvt Ltd' },
                    { id: 'purpose', label: 'Purpose of NDA', type: 'text', placeholder: 'e.g. Technical Evaluation' },
                    { id: 'state', label: 'Jurisdiction State', type: 'text', placeholder: 'e.g. Maharashtra' }
                ],
                content: (d) => `
                    <h3>MUTUAL NON-DISCLOSURE AGREEMENT</h3>
                    <p>This Agreement is executed on <strong>${new Date().toLocaleDateString('en-IN')}</strong> by and between <strong><span class="highlight">${d.company_name || '[Company Name]'}</span></strong> and <strong><span class="highlight">${d.party_b || '[Second Party]'}</span></strong>.</p>
                    
                    <ol>
                        <li><span class="clause-number">Objective:</span> The Parties are exploring a business relationship regarding <strong><span class="highlight">${d.purpose || '[Purpose]'}</span></strong>, which requires the mutual disclosure of Confidential Information.</li>
                        <li><span class="clause-number">Definition:</span> "Confidential Information" includes all financial, technical, and business information, encompassing "Sensitive Personal Data or Information" (SPDI) as defined under Section 43A of the <em>Information Technology Act, 2000</em>.</li>
                        <li><span class="clause-number">Exclusions:</span> Confidential Information does not include data that is already in the public domain, was independently developed without breach of this Agreement, or was known to the receiving party prior to disclosure.</li>
                        <li><span class="clause-number">Obligations:</span> The receiving party agrees to implement <em>Reasonable Security Practices and Procedures</em> as per the Information Technology Rules, 2011 to safeguard the information.</li>
                        <li><span class="clause-number">Permitted Disclosures:</span> Information may be disclosed if formally mandated by a competent Court, Tribunal, or Government Authority in India, provided prior written notice is given to the disclosing party.</li>
                        <li><span class="clause-number">Return of Materials:</span> Upon termination of discussions or written request, all tangible and digital Confidential Information must be returned or securely destroyed.</li>
                        <li><span class="clause-number">Remedies:</span> The Parties acknowledge that monetary damages may be inadequate. The disclosing party shall be entitled to seek injunctive relief under the <em>Specific Relief Act, 1963</em>.</li>
                        <li><span class="clause-number">No License:</span> Nothing in this Agreement grants any license, copyright, patent, or intellectual property rights to the receiving party.</li>
                        <li><span class="clause-number">Dispute Resolution:</span> Any disputes shall be settled via arbitration under the <em>Arbitration and Conciliation Act, 1996</em>, by a sole arbitrator appointed mutually.</li>
                        <li><span class="clause-number">Jurisdiction:</span> This Agreement is governed by the laws of India, subject to the exclusive jurisdiction of the courts in <strong><span class="highlight">${d.state || '[State]'}</span></strong>.</li>
                    </ol>
                `
            },
            joining: {
                title: "Joining Letter",
                showParty2Signature: true,
                fields: [
                    { id: 'employee', label: 'Employee Name', type: 'text', placeholder: 'e.g. Sneha Gupta' },
                    { id: 'emp_id', label: 'Employee ID', type: 'text', placeholder: 'e.g. EMP-001' },
                    { id: 'department', label: 'Department', type: 'text', placeholder: 'e.g. Engineering' },
                    { id: 'pan', label: 'PAN Number', type: 'text', placeholder: 'e.g. ABCDE1234F' },
                    { id: 'aadhaar', label: 'Aadhaar Number', type: 'text', placeholder: 'e.g. 1234 5678 9012' }
                ],
                content: (d) => `
                    <h3>JOINING REPORT & DECLARATION</h3>
                    <p>Date: <strong>${new Date().toLocaleDateString('en-IN')}</strong></p>
                    <p>To,<br>The Human Resources Department,<br><strong><span class="highlight">${d.company_name || '[Company Name]'}</span></strong></p>
                    
                    <p>Subject: Joining Confirmation and Submission of Statutory Declarations.</p>
                    <p>Dear Sir/Madam,</p>
                    <p>I confirm my formal joining in the position of _________ within the <strong><span class="highlight">${d.department || '[Department]'}</span></strong> department, effective today. My assigned Employee ID is <strong><span class="highlight">${d.emp_id || '[EMP ID]'}</span></strong>.</p>
                    
                    <h4>Statutory Declarations</h4>
                    <ol>
                        <li><span class="clause-number">Income Tax Compliance:</span> I submit my PAN <strong><span class="highlight">${d.pan || '[PAN]'}</span></strong> and Aadhaar <strong><span class="highlight">${d.aadhaar || '[Aadhaar]'}</span></strong> for TDS compliance under the <em>Income Tax Act, 1961</em>.</li>
                        <li><span class="clause-number">Provident Fund Validation:</span> I confirm that my Universal Account Number (UAN) and past service details have been provided for compliance under the <em>EPF & MP Act, 1952</em>.</li>
                        <li><span class="clause-number">Previous Employment:</span> I declare that I have completed the full relieving formalities with my previous employer and will provide Form 16 / Relieving Letter as requested.</li>
                        <li><span class="clause-number">Bank Account:</span> I have provided accurate bank details for the timely credit of remuneration and strictly authorize the same.</li>
                        <li><span class="clause-number">Background Verification:</span> I hereby grant explicit consent for background checks regarding my employment and educational records.</li>
                        <li><span class="clause-number">Policy Accord:</span> I acknowledge the receipt of the Company's Code of Conduct, POSH Policy, and Employee Handbook, and commit to strictly abiding by them.</li>
                    </ol>
                `
            },
            employment: {
                title: "Employment Contract",
                showParty2Signature: true,
                fields: [
                    { id: 'emp_name', label: 'Employee Name', type: 'text', placeholder: 'e.g. Amit Verma' },
                    { id: 'role', label: 'Designation', type: 'text', placeholder: 'e.g. Operations Manager' },
                    { id: 'notice', label: 'Notice Period (Days)', type: 'select', options: ['30 Days', '60 Days', '90 Days'] },
                    { id: 'probation', label: 'Probation (Months)', type: 'text', placeholder: 'e.g. 6' },
                    { id: 'city', label: 'Job City', type: 'text', placeholder: 'e.g. Bangalore' }
                ],
                content: (d) => `
                    <h3>EMPLOYMENT AGREEMENT</h3>
                    <p>This Agreement is executed on <strong>${new Date().toLocaleDateString('en-IN')}</strong> by <strong><span class="highlight">${d.company_name || '[Company]'}</span></strong> (Hereinafter "Employer") and <strong><span class="highlight">${d.emp_name || '[Employee]'}</span></strong> (Hereinafter "Employee").</p>
                    
                    <ol>
                        <li><span class="clause-number">Appointment:</span> The Employee is appointed as <strong><span class="highlight">${d.role || '[Role]'}</span></strong>, initially posted at the <strong><span class="highlight">${d.city || '[City]'}</span></strong> office.</li>
                        <li><span class="clause-number">Probation:</span> The duration of probation strictly shall be <strong><span class="highlight">${d.probation || '6'}</span> months</strong>. Confirmation of employment shall be communicated in writing.</li>
                        <li><span class="clause-number">Remuneration & Benefits:</span> Remuneration includes Basic Pay, HRA, and Special Allowances, incorporating provident fund deductions pursuant to the <em>Employees' Provident Funds and Miscellaneous Provisions Act, 1952</em>.</li>
                        <li><span class="clause-number">Gratuity:</span> Payment of gratuity shall be eligible upon completion of five continuous years of service, in accordance with the <em>Payment of Gratuity Act, 1972</em>.</li>
                        <li><span class="clause-number">Maternity Benefits:</span> Female employees shall be entitled to maternity benefits as strictly prescribed under the <em>Maternity Benefit Act, 1961</em>.</li>
                        <li><span class="clause-number">Data Privacy:</span> The Employee must strictly protect personal data in compliance with the <em>Digital Personal Data Protection (DPDP) Act, 2023</em>.</li>
                        <li><span class="clause-number">Intellectual Property Rights:</span> The Employer exclusively retains all IPRs generated by the Employee during service, compliant with the <em>Copyright Act, 1957</em>.</li>
                        <li><span class="clause-number">Non-Compete:</span> The Employee shall not engage in any competing business during the term of employment (Subject to Section 27, <em>Indian Contract Act, 1872</em> exceptions).</li>
                        <li><span class="clause-number">Termination:</span> This Agreement may be terminated by either side rendering a <strong><span class="highlight">${d.notice || '30 Days'}</span></strong> written notice or salary in lieu thereof.</li>
                        <li><span class="clause-number">Governing Law:</span> This Agreement shall be governed by the laws of India. Any disputes are subject to the exclusive jurisdiction of the courts corresponding to the Employer's registered office.</li>
                    </ol>
                `
            },
            posh: {
                title: "POSH Policy",
                showParty2Signature: false,
                fields: [
                    { id: 'icc_head', label: 'ICC Presiding Officer', type: 'text', placeholder: 'e.g. Priya Sharma' },
                    { id: 'email', label: 'Grievance Email', type: 'text', placeholder: 'e.g. posh@company.com' },
                    { id: 'ext_member', label: 'External NGO Member', type: 'text', placeholder: 'e.g. Kavita Rao' }
                ],
                content: (d) => `
                    <h3>PREVENTION OF SEXUAL HARASSMENT (POSH) POLICY</h3>
                    <p><strong><span class="highlight">${d.company_name || '[Company Name]'}</span></strong> is fundamentally committed to providing a safe, secure, and harassment-free work environment in absolute compliance with the <em>Sexual Harassment of Women at Workplace (Prevention, Prohibition and Redressal) Act, 2013</em>.</p>

                    <ol>
                        <li><span class="clause-number">Scope:</span> This policy applies uniformly to all employees across roles, management, contractors, and visitors operating within company premises.</li>
                        <li><span class="clause-number">Definition:</span> "Sexual Harassment" includes unwelcome physical contact, demands for sexual favors, sexually colored remarks, showing pornography, or other unwelcome physical, verbal, or non-verbal sexual conduct, per Section 2(n) of the Act.</li>
                        <li><span class="clause-number">Internal Complaints Committee (ICC):</span> Under Section 4 of the Act, an ICC has been constituted, headed by the Presiding Officer <strong><span class="highlight">${d.icc_head || '[ICC Head]'}</span></strong> and inclusive of an external representative <strong><span class="highlight">${d.ext_member || '[NGO Member]'}</span></strong>.</li>
                        <li><span class="clause-number">Filing a Complaint:</span> Any aggrieved individual must report the incident in writing within three months of occurrence to the ICC via <strong><span class="highlight">${d.email || '[Email]'}</span></strong>.</li>
                        <li><span class="clause-number">Conciliation:</span> The ICC may, at the request of the aggrieved, initiate steps under Section 10 to resolve the matter through conciliation prior to formal inquiry, provided no monetary settlement constitutes the basis of conciliation.</li>
                        <li><span class="clause-number">Inquiry Procedure:</span> Formal inquiries under Section 11 must be conducted adhering to the principles of natural justice and must conclude within a statutory limit of 90 days.</li>
                        <li><span class="clause-number">Interim Measures:</span> The ICC holds authority to recommend interim relief, such as transferring the aggrieved party or the respondent, or granting paid leave during the inquiry.</li>
                        <li><span class="clause-number">Disciplinary Action:</span> Proven allegations will lead to stringent disciplinary actions, including but not limited to written warnings, suspension, forfeiture of increment, or absolute termination of employment.</li>
                        <li><span class="clause-number">Confidentiality & Anti-Retaliation:</span> Absolute confidentiality of the proceedings is mandated. The Company severely prohibits any form of retaliation or victimization against the complainant.</li>
                        <li><span class="clause-number">False/Malicious Complaints:</span> Section 14 provisions apply for malicious complaints. If the ICC ascertains the complaint was strictly malicious or backed by forged documents, rigid disciplinary action shall be taken against the complainant.</li>
                    </ol>
                `
            },
            coc: {
                title: "Code of Conduct",
                showParty2Signature: false,
                fields: [
                    { id: 'hr_head', label: 'HR Head Name', type: 'text', placeholder: 'e.g. Vikram Singh' },
                    { id: 'gifts', label: 'Gift Value Limit (₹)', type: 'text', placeholder: 'e.g. 2000' }
                ],
                content: (d) => `
                    <h3>CODE OF CONDUCT AND ETHICS</h3>
                    <p>This Code outlines the uncompromising ethical and professional standards intended for all employees, directors, and associates representing <strong><span class="highlight">${d.company_name || '[Company]'}</span></strong>.</p>

                    <ol>
                        <li><span class="clause-number">Professional Integrity:</span> Personnel must conduct all company business with absolute honesty, transparency, and high ethical standards.</li>
                        <li><span class="clause-number">Anti-Bribery & Corruption:</span> In compliance with the <em>Prevention of Corruption Act, 1988</em>, employees shall categorically neither offer nor accept illicit gratifications, bribes, or kickbacks.</li>
                        <li><span class="clause-number">Gifts and Hospitality:</span> Receiving functional business gifts or hospitality strictly exceeding <strong>₹ <span class="highlight">${d.gifts || '2000'}</span></strong> from clients or vendors without the explicit written approval of <strong><span class="highlight">${d.hr_head || '[HR Head]'}</span></strong> is prohibited.</li>
                        <li><span class="clause-number">Conflict of Interest:</span> Employees must completely sever unapproved external employments and promptly disclose any personal or financial interests conflicting with company affairs.</li>
                        <li><span class="clause-number">Whistleblower Policy:</span> Formulated in line with Section 177 of the <em>Companies Act, 2013</em>, employees are protected while reporting instances of fraud, misappropriation, or unethical conduct.</li>
                        <li><span class="clause-number">Data Privacy:</span> Employees must strictly handle personal, consumer, and corporate data complying with the <em>Digital Personal Data Protection Act, 2023</em> and prevailing IT regulations.</li>
                        <li><span class="clause-number">Insider Trading:</span> As delineated under the SEBI (Prohibition of Insider Trading) Regulations, trading in securities based on Unpublished Price Sensitive Information (UPSI) is an illegal offense and strictly barred.</li>
                        <li><span class="clause-number">Equal Opportunity Employer:</span> <strong><span class="highlight">${d.company_name || '[Company]'}</span></strong> enforces non-discrimination regarding caste, religion, gender, or disability.</li>
                        <li><span class="clause-number">Protection of Company Assets:</span> Intellectual property, hardware, corporate funds, and software tools must be protected and used solely for legitimate commercial imperatives.</li>
                        <li><span class="clause-number">Media & Public Relations:</span> Only designated representatives shall issue public statements, press releases, or social media statements on behalf of the organization.</li>
                    </ol>
                `
            },
            leave: {
                title: "Leave Policy",
                showParty2Signature: false,
                fields: [
                    { id: 'casual', label: 'Casual Leaves (Annual)', type: 'text', placeholder: 'e.g. 12' },
                    { id: 'earned', label: 'Earned Leaves (Annual)', type: 'text', placeholder: 'e.g. 15' },
                    { id: 'sick', label: 'Sick Leaves (Annual)', type: 'text', placeholder: 'e.g. 12' },
                    { id: 'maternity', label: 'Maternity Leave (Weeks)', type: 'text', placeholder: 'e.g. 26' },
                    { id: 'paternity', label: 'Paternity Leave (Days)', type: 'text', placeholder: 'e.g. 5' }
                ],
                content: (d) => `
                    <h3>LEAVE AND ATTENDANCE POLICY</h3>
                    <p>This Leave Policy legally governs the leave entitlements, approvals, and regulations for personnel engaged at <strong><span class="highlight">${d.company_name || '[Company Name]'}</span></strong>.</p>

                    <ol>
                        <li><span class="clause-number">Statutory Compliance:</span> Leave grants comply with the overarching directives framed under the indigenous <em>State Shops and Establishments Act</em>.</li>
                        <li><span class="clause-number">Casual Leave (CL):</span> Employees are entitled to <strong><span class="highlight">${d.casual || '12'}</span></strong> days of Casual Leave annually to attend to unforeseen personal exigencies.</li>
                        <li><span class="clause-number">Earned Leave (EL):</span> <strong><span class="highlight">${d.earned || '15'}</span></strong> days of Earned Leaves/Privilege Leaves are credited per annum, eligible for encashment adhering to statutory ceilings.</li>
                        <li><span class="clause-number">Sick Leave (SL):</span> <strong><span class="highlight">${d.sick || '12'}</span></strong> days of Sick Leaves are provisioned yearly. Medical certificate production is mandatory for ailments spanning beyond 3 successive days.</li>
                        <li><span class="clause-number">Maternity Benefit:</span> Eligible female employees receive <strong><span class="highlight">${d.maternity || '26'}</span> weeks</strong> of paid maternity leave, compliant with the <em>Maternity Benefit (Amendment) Act, 2017</em>.</li>
                        <li><span class="clause-number">Paternity Leave:</span> Male employees are provisioned <strong><span class="highlight">${d.paternity || '5'}</span> days</strong> of paid paternity leave abutting the child's birth.</li>
                        <li><span class="clause-number">National & Festival Holidays:</span> Granted as per the obligatory state gazette notifications under the <em>National and Festival Holidays Act</em>, including Republic Day, Independence Day, and Gandhi Jayanti.</li>
                        <li><span class="clause-number">Approval Precedent:</span> Except against immediate medical emergencies, prior submission and managerial approval using the HR Management System are mandatory for proceeding on leave.</li>
                        <li><span class="clause-number">Carry Forward rules:</span> Unused ELs can be routinely carried forward to the subsequent calendar year up to a prescribed limit, whilst unutilized CLs and SLs traditionally lapse.</li>
                        <li><span class="clause-number">Notice Period Dynamics:</span> Privilege leaves concurrently cannot be clubbed with, or comprehensively utilized towards off-setting the mandated Notice Period, save exceptional managerial sanction.</li>
                    </ol>
                `
            }
        };"""

content = re.sub(r'const templates = \{[\s\S]*?leave: \{[\s\S]*?\}\s*\n\s*\};\n', new_templates + '\n', content)

# 3. Update autoFillDemo function
new_autofill = """        function autoFillDemo() {
            const data = {
                'offer': { company_name: 'TechNova Solutions India Pvt Ltd', candidate: 'Neeraj Sharma', role: 'Senior Frontend Developer', salary: '18,50,000', join_date: '15 May 2026', probation: '6', city: 'Pune' },
                'nda': { company_name: 'TechNova Solutions India Pvt Ltd', party_b: 'DataSync Corp Pvt Ltd', purpose: 'API Integration Testing', state: 'Delhi' },
                'joining': { company_name: 'TechNova Solutions India Pvt Ltd', employee: 'Neeraj Sharma', emp_id: 'TN-0492', department: 'Engineering', pan: 'ASDFG1234H', aadhaar: '3456 7890 1234' },
                'employment': { company_name: 'TechNova Solutions India Pvt Ltd', emp_name: 'Neeraj Sharma', role: 'Senior Frontend Developer', notice: '60 Days', probation: '6', city: 'Pune' },
                'posh': { company_name: 'TechNova Solutions India Pvt Ltd', icc_head: 'Ms. Anjali Desai', email: 'icc-reports@technova.in', ext_member: 'Dr. Sunita Rao (WWC NGO)' },
                'coc': { company_name: 'TechNova Solutions India Pvt Ltd', hr_head: 'Mr. Rohan Kulkarni', gifts: '5000' },
                'leave': { company_name: 'TechNova Solutions India Pvt Ltd', casual: '10', earned: '18', sick: '12', maternity: '26', paternity: '5' }
            }[currentKey];"""

content = re.sub(r'function autoFillDemo\(\) \{[\s\S]*?\}\[currentKey\];', new_autofill, content)


with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated builder.html successfully!")
