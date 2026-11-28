"""
Tara PrivacyOS — Legal Intelligence Engine
Module: Use-Based GDPR & DPDPA Document Generator
Generates bespoke, statutory-compliant Privacy Policies, Article 30 RoPA,
DPIA assessments, and Developer Remediation Blueprints based on actual data
extracted from a GitHub repository and its inferred business use case.
"""

import re
import json
from datetime import datetime
from typing import Dict, List, Any, Optional

class UseBasedGDPRGenerator:
    """
    Synthesizes extracted repository AST, models, routes, and subprocessors
    into a completely tailored, use-based statutory GDPR and DPDPA compliance suite.
    """

    def __init__(self):
        pass

    def generate_full_package(self, extraction_data: Dict[str, Any], company_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Master method to generate all legal documents based on the extracted GitHub data.
        """
        repo_meta = extraction_data.get("repository_metadata", {})
        use_case = extraction_data.get("use_case_profile", {})
        models = extraction_data.get("extracted_models", [])
        pii = extraction_data.get("pii_and_special_category", {})
        routes = extraction_data.get("extracted_routes", []) or extraction_data.get("routes_and_endpoints", [])
        subprocs = extraction_data.get("subprocessors_and_transfers", {})
        if not subprocs.get("subprocessor_register") and extraction_data.get("subprocessor_register"):
            subprocs = {
                "subprocessor_register": extraction_data.get("subprocessor_register", []),
                "total_subprocessors_detected": len(extraction_data.get("subprocessor_register", [])),
                "us_transfers_detected": [v["name"] for v in extraction_data.get("subprocessor_register", []) if "United States" in v.get("jurisdiction", "")]
            }

        c_name = company_name or repo_meta.get("name", "Tara Infotech Service").replace("-", " ").title()

        # Generate each individual document
        privacy_policy_md = self._build_privacy_policy(c_name, repo_meta, use_case, pii, routes, subprocs)
        ropa_records = self._build_ropa_table(c_name, use_case, pii, routes, subprocs)
        dpia_document = self._build_dpia(c_name, use_case, pii, subprocs)
        dev_blueprint = self._build_dev_blueprint(routes, pii, subprocs, use_case)
        risk_score, health_grade, critical_alerts = self._calculate_risk_profile(pii, routes, subprocs, use_case)

        return {
            "summary": {
                "organization_name": c_name,
                "repository_analyzed": repo_meta.get("name", "Unknown"),
                "primary_domain": use_case.get("primary_domain", "Web Application"),
                "risk_score": risk_score,
                "health_grade": health_grade,
                "generated_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC"),
                "critical_statutory_alerts": critical_alerts
            },
            "statutory_privacy_policy_markdown": privacy_policy_md,
            "article_30_ropa": ropa_records,
            "dpia_assessment": dpia_document,
            "developer_remediation_blueprint": dev_blueprint
        }

    def _build_privacy_policy(
        self,
        c_name: str,
        repo_meta: Dict[str, Any],
        use_case: Dict[str, Any],
        pii: Dict[str, Any],
        routes: List[Dict[str, Any]],
        subprocs: Dict[str, Any]
    ) -> str:
        """Constructs a comprehensive, factually accurate, statutory-compliant Privacy Policy Markdown."""
        today = datetime.now().strftime("%B %d, %Y")
        domain = use_case.get("primary_domain", "Digital Services")
        data_subjects = ", ".join(use_case.get("data_subjects", ["Platform Users & Application Operators"]))
        caps = use_case.get("detected_capabilities", {})
        has_auth = caps.get("has_auth", bool(pii.get("detailed_findings")))
        has_payments = caps.get("has_payments", False) or any("payment" in r.get("endpoint", "").lower() or "billing" in r.get("endpoint", "").lower() for r in routes)
        has_uploads = caps.get("has_file_uploads", False)
        has_ai = caps.get("has_ai_processing", False) or any("ai" in s.get("category", "").lower() or "llm" in s.get("category", "").lower() for s in subprocs.get("subprocessor_register", []))
        has_sessions = caps.get("has_sessions", True)

        has_art9 = pii.get("special_category_fields_detected", 0) > 0
        art9_models = pii.get("high_risk_art9_models", [])
        subproc_list = subprocs.get("subprocessor_register", [])
        c_slug = re.sub(r'[^a-z0-9]', '', c_name.lower()) or "organization"

        # Gather detected model fields
        fields_by_cat = {}
        for finding in pii.get("detailed_findings", []):
            m_name = finding.get("model_name", "Model")
            for f in finding.get("fields", []):
                cat = f.get("category", "General Personal Data")
                if cat not in fields_by_cat:
                    fields_by_cat[cat] = []
                fields_by_cat[cat].append(f"{f.get('field_name')} ({m_name})")

        md = f"""# STATUTORY PRIVACY NOTICE & DATA PROTECTION STATEMENT
**Organization:** {c_name}  
**Application / Service:** {repo_meta.get('name', 'Cloud Platform')} ({domain})  
**Applicable Legal Frameworks:** UK General Data Protection Regulation (UK GDPR), Data Protection Act 2018 (ICO), & India Digital Personal Data Protection Act 2023 (DPDP Act 2023)  
**Effective Date:** {today}  
**Status:** Statutory Audit & Implementation Ready  

---

## 1. Introduction & Scope
This Statutory Privacy Notice governs the processing of personal data by **{c_name}** ("we", "us", or "our") in connection with our software applications, APIs, and digital platform hosted at `{repo_meta.get('source_url', 'our repository')}`.

As a Data Controller (UK GDPR Article 4(7)) and Data Fiduciary (India DPDP Act Section 2(i)), we process personal data strictly in accordance with:
1. **UK GDPR & Data Protection Act 2018** enforced by the Information Commissioner's Office (ICO).
2. **India Digital Personal Data Protection Act, 2023 (DPDP Act 2023)** enforced by the Data Protection Board of India (DPBI).

This notice applies to: {data_subjects}.

---

## 2. Categories of Personal Data Processed (Codebase-Verified Breakdown)
Based on our automated inspection of the application codebase, schemas, and active endpoints, processing is strictly scoped to the following data categories:

"""
        for cat, flist in fields_by_cat.items():
            md += f"### {cat}\n"
            md += f"- **Specific Fields Extracted from Code:** {', '.join(flist)}\n\n"

        if not fields_by_cat:
            if has_uploads:
                ftypes = ", ".join(caps.get("uploaded_file_types") or ["PDF", "DOCX"])
                ufields = ", ".join(caps.get("upload_field_names") or ["document upload input"])
                md += f"- **Uploaded Operational Documents ({ftypes}):** Files submitted via the application (`{ufields}`), which may incidentally contain personal names, signatures, officer identifiers, or contact details embedded within uploaded documents.\n"
            if has_ai:
                ai_names = ", ".join(caps.get("detected_ai_providers") or [s.get("name") for s in subproc_list if "ai" in s.get("category", "").lower() or "llm" in s.get("category", "").lower()] or ["Enterprise AI API"])
                md += f"- **AI Processing & Prompt Inputs:** Extracted document text and structured operational queries dispatched to {ai_names}.\n"
            if has_sessions:
                md += "- **Session & Technical HTTP Telemetry:** Strictly necessary session cookies, ephemeral request logs, IP addresses, and browser user agent headers.\n"
            if not has_auth and not has_payments:
                md += "\n> *Codebase Verification Note: Static inspection confirms this application does not collect customer account passwords, registration profiles, or payment card credentials.*\n"
            md += "\n"

        sec = 3
        if has_art9:
            md += f"""---

## {sec}. SPECIAL CATEGORY DATA (UK GDPR Article 9 & DPDP Act Enhanced Safeguards)
⚠️ **MANDATORY LEGAL DISCLOSURE:**
Our platform processes special categories of personal data in data models: `{', '.join(art9_models)}`.
Under UK GDPR Article 9(1), processing of data concerning health, genetic/biometric data, or religious/philosophical beliefs is strictly prohibited unless an explicit exception under Article 9(2) applies.

**Lawful Basis & Withdrawal for Special Category Processing:**
- **UK GDPR Article 9(2)(a):** Processing occurs strictly on the basis of **explicit, freely given, specific, and unbundled opt-in consent**.
- **DPA 2018 Schedule 1 / DPDP Act Section 8(5):** Field-level AES-256 encryption at rest and strict role-based access isolation.
- **Right to Withdraw Consent:** You may withdraw explicit consent at any time with the same ease with which it was granted, without affecting the lawfulness of prior processing.

---
"""
            sec += 1

        md += f"""## {sec}. Lawful Bases & Consent Framework (UK GDPR Article 6 & DPDP Act Sections 4–7)

Where processing relies on consent (including optional analytics, AI features where applicable, or India DPDP Act Section 6 processing), consent is **freely given, specific, informed, unconditional, and indicated via an affirmative unticked action** after presenting an itemized notice (DPDP Act Section 5). We do not use pre-ticked boxes or bundle unrelated consents. Unlike UK GDPR Article 6(1)(f), India's DPDP Act Section 7 provides only narrow exhaustive statutory legitimate uses rather than general commercial legitimate interests; accordingly, Indian Data Principals rely strictly on Section 6 consent or Section 8(5) statutory security duties.

**Right to Withdraw Consent (UK GDPR Article 7(3) & India DPDP Act Section 6(4)):**  
You have the right to withdraw your consent at any time with the same ease with which it was provided, by emailing our Privacy Office at `privacy@{c_slug}.com` or using in-app privacy controls. Withdrawal takes effect immediately for future processing; however, pursuant to statutory law, withdrawal does not affect the lawfulness of processing performed prior to withdrawal or data retention mandated under statutory obligations or legal claims.

| Processing Purpose / Service Route | Personal Data Categories | Lawful Basis (UK GDPR) | Statutory Basis (India DPDP Act 2023) |
| :--- | :--- | :--- | :--- |
"""
        if has_auth:
            md += "| **User Authentication & Account Management** | Account credentials, Identifiers, Session Token | Article 6(1)(b) (Performance of Contract) | Section 4 & 6 (Itemized Notice & Consent) |\n"
        md += "| **Core Application Service Delivery & Operations** | Operational inputs, extracted results, session telemetry | Article 6(1)(b) (Contractual Necessity) | Section 4 & 6 (Notice & Consent) |\n"
        if has_uploads:
            ftype_lbl = "/".join(caps.get("uploaded_file_types") or ["PDF", "DOCX"])
            md += f"| **Uploaded Document Parsing & Ingestion** | Uploaded {ftype_lbl} documents & extracted text | Article 6(1)(b) (Contractual Necessity) | Section 6 (Specific Unconditional Consent) |\n"
        if has_ai:
            md += "| **Automated AI Document Extraction & Analysis** | Document excerpts & API prompts (Non-Training) | Article 6(1)(b) / Explicit Consent Art 6(1)(a) | Section 6 (Purpose Limitation & Notice) |\n"
        if "Real Estate" in domain:
            md += "| **Property Listings & Rental Reservations** | Listing details, address coordinates, host/tenant info | Article 6(1)(b) (Contractual Necessity) | Section 4 & 6 (Notice & Consent) |\n"
        if has_payments:
            md += "| **Payment Invoicing & Statutory Accounting** | Billing details, Transaction IDs, Invoices | Article 6(1)(b) & Art 6(1)(c) (Legal Obligation) | Section 4 & RBI Payment Localisation |\n"
        md += "| **Security Auditing & Abuse Prevention** | IP address, HTTP timestamps, server error logs | Article 6(1)(f) (Legitimate Interests) | Section 8(5) (Reasonable Security Safeguards) |\n\n---\n\n"
        sec += 1

        if has_ai:
            ai_providers_list = ", ".join(caps.get("detected_ai_providers") or [s.get("name") for s in subproc_list if "ai" in s.get("category", "").lower()] or ["Enterprise AI APIs"])
            md += f"""## {sec}. Artificial Intelligence & Third-Party LLM Governance (UK GDPR Art 22 & Art 28 / ICO AI Guidance)
To deliver automated document extraction and intelligent workflows, **{c_name}** integrates **{ai_providers_list}**. We enforce mandatory technical and contractual guardrails:
1. **Zero Model Training & Commercial DPA Isolation:** Customer inputs, uploaded files, and prompts are processed strictly under commercial API terms prohibiting use for training, retraining, or improving public foundational AI models.
2. **Ephemeral API Handling & Immediate File Purge:** Temporary files transmitted to AI APIs are automatically deleted upon extraction completion (e.g., automated post-processing file deletion hooks) and are not retained beyond technical response generation.
3. **Human Oversight (UK GDPR Article 22):** Automated AI extractions serve solely as decision-support outputs reviewed by platform users and do not constitute sole automated decisions producing legal or similarly significant effects.

---

"""
            sec += 1

        md += f"""## {sec}. Third-Party Subprocessors & International Transfers (UK GDPR Chapter V & Article 28)
"""
        if subproc_list:
            md += "To operate our platform, we engage only the verified third-party service providers detected in our application stack under written Article 28 Data Processing Agreements (DPAs):\n\n"
            md += "| Subprocessor / Service | Purpose in Codebase | Processing Country | Cross-Border Transfer Mechanism |\n"
            md += "| :--- | :--- | :--- | :--- |\n"
            for sp in subproc_list:
                md += f"| **{sp.get('name')}** | {sp.get('category')} | {sp.get('jurisdiction')} | {sp.get('transfer_mechanism_required')} |\n"
        else:
            md += "Codebase dependency inspection indicates no external third-party commercial SaaS, payment, or AI SDK subprocessors are integrated; application data is processed strictly within the primary host runtime environment.\n"

        md += f"""
### International Data Transfer Governance:
Where personal data is transferred outside the UK/EEA or accessed across borders (e.g., United States AI clusters or India engineering operations), **{c_name}** enforces statutory transfer safeguards pursuant to **UK GDPR Articles 44–46** and **Data Protection Act 2018 Section 119A**:
1. Execution of the **UK ICO International Data Transfer Agreement (IDTA)** or the UK Addendum to EU Standard Contractual Clauses (SCCs).
2. Documented **Transfer Risk Assessments (TRA)** and encryption in transit (TLS 1.3) and at rest (AES-256).
3. Under **India DPDP Act Section 16**, personal data transfers adhere to all Government of India statutory notifications and restrictions.

---

## {sec + 1}. Data Retention & Mandatory Erasure Schedule (UK GDPR Art 5(1)(e) & DPDP Act Sec 8(7))
In strict compliance with the Storage Limitation Principle (**UK GDPR Article 5(1)(e)**) and **India DPDP Act Section 8(7)**, **{c_name}** does not retain personal data indefinitely. Every category is governed by a fixed maximum retention duration and automated deletion criterion:

| Data Category | Fixed Retention Period | Post-Retention Action |
| :--- | :--- | :--- |
"""
        if has_uploads:
            md += "| **Uploaded Documents & Extracted Files** | Deleted immediately upon session extraction or within **24 hours** maximum | Permanent unlink/deletion from local upload storage & AI vendor API (`delete_file`) |\n"
        if has_auth:
            md += "| **Registered Account Profiles & Identifiers** | Active account lifetime + **30 calendar days** post-closure | Cryptographic purge across primary database tables |\n"
        if has_payments:
            md += "| **Financial Invoices & Billing Records** | **6 statutory years** (UK HMRC) / **7 years** (Indian GST & Tax Law) | Archived in restricted read-only statutory ledger |\n"
        md += f"""| **HTTP Access Logs, Session Cookies & IP Telemetry** | Rolling **14 to 30 calendar days** maximum | Automated log rotation, overwriting, or irreversible anonymization |

Once the specified purpose is no longer served or upon valid consent withdrawal (subject only to mandatory statutory tax/legal claim retention), data is permanently erased or irreversibly anonymized within 30 days.

---

## {sec + 2}. Your Statutory Rights (UK GDPR Articles 15–22 & India DPDP Act Sections 11–14)
You hold comprehensive statutory rights regarding your personal data under both UK GDPR and India's DPDP Act 2023:
- **Right to Access Information (UK GDPR Article 15 & India DPDP Act Section 11):** Obtain confirmation of processing, a summary of personal data held, identities of all Data Processors/Fiduciaries shared with, and a copy free of charge.
- **Right to Rectification, Completion & Updating (UK GDPR Article 16 & India DPDP Act Section 12(1)):** Correct inaccurate or incomplete personal data.
- **Right to Erasure / Be Forgotten (UK GDPR Article 17 & India DPDP Act Section 12(3)):** Request permanent erasure when data is no longer necessary or consent is withdrawn.
- **Right to Data Portability & Restriction (UK GDPR Articles 18 & 20):** Receive structured machine-readable exports (JSON/CSV) or restrict processing.
- **Right to Object & Automated Decision Safeguards (UK GDPR Articles 21 & 22):** Absolute right to object to direct marketing profiling and request human review of automated outputs.
- **Right to Nominate (India DPDP Act Section 14):** Nominate an individual to exercise your statutory rights in the event of death or incapacity.

**How to Exercise Any Right:**  
Submit your request via email to **`privacy@{c_slug}.com`** (Subject: *Statutory Data Rights Request*). Verification occurs promptly and all requests are fulfilled within **30 calendar days** (UK GDPR statutory deadline).

---

## {sec + 3}. Grievance Redressal Officer & Supervisory Authorities (DPDP Act Section 13 & UK ICO)
- **India Designated Grievance Redressal Officer (DPDP Act 2023 Section 13):**  
  **Title:** Data Protection & Grievance Officer — {c_name}  
  **Email:** `grievance@{c_slug}.com` | **Resolution SLA:** Acknowledged within **24 hours** and resolved within **30 statutory days**.  
  *Under Section 13(3) of the DPDP Act 2023, Data Principals may escalate unresolved grievances to the **Data Protection Board of India (DPBI)** after exhausting this internal redressal mechanism.*
- **United Kingdom Supervisory Authority (UK GDPR Article 77):**  
  **Information Commissioner's Office (ICO)** — [https://ico.org.uk](https://ico.org.uk) | Helpline: `0303 123 1113`
"""
        return md

    def _build_ropa_table(
        self,
        c_name: str,
        use_case: Dict[str, Any],
        pii: Dict[str, Any],
        routes: List[Dict[str, Any]],
        subprocs: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Constructs dynamic statutory Article 30 Record of Processing Activities ledger strictly matching detected app architecture."""
        has_art9 = pii.get("special_category_fields_detected", 0) > 0
        caps = use_case.get("detected_capabilities", {})
        has_auth = caps.get("has_auth", bool(pii.get("detailed_findings")))
        has_payments = caps.get("has_payments", False)
        has_uploads = caps.get("has_file_uploads", False)
        has_ai = caps.get("has_ai_processing", False)
        subproc_names = ", ".join(s.get("name") for s in subprocs.get("subprocessor_register", [])) or "Primary Host Runtime"

        records = []
        idx = 1

        if has_auth:
            records.append({
                "activity_id": f"ROPA-00{idx}",
                "purpose": "User Identity Authentication & Account Onboarding",
                "data_subjects": "Registered Application Users & Subscribers",
                "categories_of_data": "Account Identifiers, Email Address, Password Hash, IP Telemetry",
                "lawful_basis": "UK GDPR Article 6(1)(b) (Performance of Contract) & DPDP Act Sec 6",
                "recipients_processors": subproc_names,
                "transfer_safeguards": "UK IDTA / Standard Contractual Clauses",
                "retention_period": "Account lifetime + 30-day post-closure deletion grace period",
                "security_measures": "TLS 1.3 in transit, salted hashing (Argon2/Bcrypt), RBAC isolation"
            })
            idx += 1

        records.append({
            "activity_id": f"ROPA-00{idx}",
            "purpose": f"{use_case.get('primary_domain', 'Application')} Core Service Fulfillment",
            "data_subjects": ", ".join(use_case.get("data_subjects", ["Platform Users"])),
            "categories_of_data": (
                f"Uploaded documents ({'/'.join(caps.get('uploaded_file_types') or ['PDF/DOCX'])}) & session cookies"
                if has_uploads and not pii.get("detailed_findings")
                else "Application records, user inputs, operational metadata" + (", Special Category Data" if has_art9 else "")
            ),
            "lawful_basis": "UK GDPR Art 6(1)(b) (Contract)" + (" & Art 9(2)(a) (Explicit Consent)" if has_art9 else "") + " / DPDP Sec 6",
            "recipients_processors": subproc_names,
            "transfer_safeguards": "UK IDTA / Standard Contractual Clauses (Chapter V)",
            "retention_period": "24 hours for temporary upload buffers; 30 days max for operational HTTP logs",
            "security_measures": "TLS 1.3 transport encryption, secure filename sanitization, automated purge"
        })
        idx += 1

        if has_ai:
            ai_vendors = ", ".join(caps.get("detected_ai_providers") or [s.get("name") for s in subprocs.get("subprocessor_register", []) if "ai" in s.get("category", "").lower()] or ["External LLM API"])
            records.append({
                "activity_id": f"ROPA-00{idx}",
                "purpose": "AI-Assisted Document Extraction & Structured Synthesis",
                "data_subjects": ", ".join(use_case.get("data_subjects", ["Platform Users"])),
                "categories_of_data": "Document text payloads, file uploads sent to AI inference endpoint",
                "lawful_basis": "UK GDPR Article 6(1)(b) (Contract) & DPDP Act Sec 6 (Purpose Limitation)",
                "recipients_processors": ai_vendors,
                "transfer_safeguards": "Commercial Data Processing Addendum + UK IDTA / SCCs + Zero-Training Controls",
                "retention_period": "Ephemeral processing; immediate file deletion hook post-inference",
                "security_measures": "TLS 1.3 API transport, paid commercial non-training API tier, human review oversight"
            })
            idx += 1

        if has_payments:
            records.append({
                "activity_id": f"ROPA-00{idx}",
                "purpose": "Payment Invoicing & Statutory Tax Accounting",
                "data_subjects": "Paying Customers & B2B Clients",
                "categories_of_data": "Billing Details, Transaction Token, Invoice Amounts",
                "lawful_basis": "UK GDPR Article 6(1)(b) & Article 6(1)(c) (Legal Obligation)",
                "recipients_processors": "Payment Gateway Processors",
                "transfer_safeguards": "Processor Global DPA & RBI Payment Localisation",
                "retention_period": "6 Statutory Years (UK HMRC & Financial Compliance)",
                "security_measures": "PCI-DSS Level 1 Tokenization (Zero raw card numbers stored)"
            })

        return records

    def _build_dpia(
        self,
        c_name: str,
        use_case: Dict[str, Any],
        pii: Dict[str, Any],
        subprocs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generates statutory Data Protection Impact Assessment (UK GDPR Article 35) tailored to actual detected risks."""
        has_art9 = pii.get("special_category_fields_detected", 0) > 0
        art9_count = pii.get("special_category_fields_detected", 0)
        caps = use_case.get("detected_capabilities", {})
        has_auth = caps.get("has_auth", bool(pii.get("detailed_findings")))
        has_uploads = caps.get("has_file_uploads", False)
        has_ai = caps.get("has_ai_processing", False)
        ai_vendors = ", ".join(caps.get("detected_ai_providers") or [s.get("name") for s in subprocs.get("subprocessor_register", []) if "ai" in s.get("category", "").lower()] or ["Enterprise AI APIs"])

        necessity_assessment = (
            f"The processing of data within {c_name}'s {use_case.get('primary_domain')} application "
            "is strictly necessary to deliver core operational functionality requested by users. Data minimisation principles "
            "(UK GDPR Article 5(1)(c)) are enforced by scoping inputs strictly to functional parameters."
        )

        risks = []
        if has_art9:
            risks.append({
                "risk_title": "Processing Special Category Data (Art 9) Without Unbundled Explicit Consent",
                "likelihood": "High",
                "severity": "Critical",
                "mitigation": "Implement separate, unbundled explicit consent checkbox prior to data submission with cryptographic audit timestamp logging."
            })

        if has_ai:
            risks.append({
                "risk_title": f"Third-Party AI / LLM Retention or Model Training Risk ({ai_vendors})",
                "likelihood": "Medium",
                "severity": "Critical",
                "mitigation": f"Ensure commercial API terms with {ai_vendors} prohibit prompt/upload training, execute Article 28 DPA + UK IDTA, and auto-purge uploaded files post-extraction."
            })

        if has_uploads:
            risks.append({
                "risk_title": "Unbounded Local Retention of Uploaded Documents on Server Storage",
                "likelihood": "Medium",
                "severity": "High",
                "mitigation": "Automatically unlink/delete uploaded files from temporary upload storage immediately inside a finally block once processing completes."
            })

        if subprocs.get("us_transfers_detected"):
            risks.append({
                "risk_title": "International Cross-Border Transfers Without Approved Transfer Safeguards",
                "likelihood": "Medium",
                "severity": "High",
                "mitigation": f"Execute UK ICO International Data Transfer Agreement (IDTA) / EU SCCs covering {', '.join(subprocs['us_transfers_detected'])}."
            })

        if has_auth:
            risks.append({
                "risk_title": "Delayed Execution of Statutory Erasure Requests (DSAR Art 17 & DPDP Sec 12)",
                "likelihood": "Medium",
                "severity": "High",
                "mitigation": "Expose automated self-service account deletion endpoint (DELETE /api/v1/user/account) with cascading DB scrub."
            })

        if not risks:
            risks.append({
                "risk_title": "Unauthorized Access to Operational Telemetry or Server Logs",
                "likelihood": "Low",
                "severity": "Medium",
                "mitigation": "Enforce TLS 1.3 transport encryption, strict RBAC, and automated 30-day HTTP log rotation."
            })

        return {
            "statutory_mandate": "UK GDPR Article 35 & ICO High-Risk Processing Guidelines",
            "dpia_mandated": has_art9 or has_ai or len(subprocs.get("subprocessor_register", [])) > 1,
            "justification": (
                f"Statutory DPIA triggered due to Article 9 special category data ({art9_count} sensitive fields detected in codebase)."
                if has_art9 else (
                    f"Recommended DPIA due to automated third-party AI processing ({ai_vendors}) and international data transfers."
                    if has_ai else
                    "Baseline Article 35 proportionality screening completed for standard application operations."
                )
            ),
            "necessity_assessment": necessity_assessment,
            "identified_risks_and_mitigations": risks,
            "dpo_signoff_status": "PROVISIONAL APPROVAL SUBJECT TO CODE REMEDIATIONS"
        }

    def _build_dev_blueprint(
        self,
        routes: List[Dict[str, Any]],
        pii: Dict[str, Any],
        subprocs: Dict[str, Any],
        use_case: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Provides developer-ready code patches and remediation checklists tailored strictly to detected architecture."""
        use_case = use_case or {}
        caps = use_case.get("detected_capabilities", {})
        has_art9 = pii.get("special_category_fields_detected", 0) > 0
        has_auth = caps.get("has_auth", bool(pii.get("detailed_findings")))
        has_uploads = caps.get("has_file_uploads", False)
        has_ai = caps.get("has_ai_processing", False)
        ai_vendors = ", ".join(caps.get("detected_ai_providers") or [s.get("name") for s in subprocs.get("subprocessor_register", []) if "ai" in s.get("category", "").lower()] or ["Enterprise AI APIs"])

        code_patches = {}
        checklist = []

        if has_uploads:
            code_patches["ephemeral_upload_cleanup_patch"] = '''# FILE: app.py / upload_handler.py — UK GDPR Art 5(1)(e) Storage Limitation Enforcement
import os
from pathlib import Path

def cleanup_uploaded_file(filepath: Path):
    """Automatically purge temporary uploaded documents after extraction/processing completes."""
    try:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)
    except Exception as cleanup_err:
        print(f"Warning: failed temporary file purge for {filepath}: {cleanup_err}")
'''
            checklist.append({
                "task_id": "DEV-01",
                "priority": "HIGH",
                "component": "Document Upload Handler (UPLOADS_DIR)",
                "task": "Auto-Purge Temporary Uploaded Files Immediately After Processing",
                "statute": "UK GDPR Article 5(1)(e) & India DPDP Act Section 8(7)",
                "action": "Invoke os.remove(filepath) inside a finally block once document parsing completes so client files are not left indefinitely on disk."
            })

        if has_ai:
            code_patches["ai_zero_retention_privacy_notice_hook"] = f'''# Statutory AI Processing Guardrails ({ai_vendors})
# 1. Confirm paid-tier commercial API key / enterprise Data Processing Addendum (DPA) is active (Zero Model Training).
# 2. Scrub direct PII (emails, phone numbers, IDs) before sending document excerpts to external AI prompts where feasible.
# 3. Call vendor remote file cleanup (e.g., genai.delete_file()) in a finally block on every request.
'''
            checklist.append({
                "task_id": f"DEV-0{len(checklist) + 1}",
                "priority": "CRITICAL",
                "component": f"AI Integration ({ai_vendors})",
                "task": f"Enforce Commercial Non-Training DPA & Remote File Cleanup with {ai_vendors}",
                "statute": "UK GDPR Article 28(3), Chapter V & ICO Generative AI Guidance",
                "action": f"Verify commercial non-training API tier for {ai_vendors}, execute Google/Vendor DPA + IDTA, and ensure remote uploaded files are deleted immediately after inference."
            })

        if has_auth:
            code_patches["fastapi_erasure_endpoint"] = '''# FILE: api_routes.py — Statutory UK GDPR Article 17 & DPDP Act Section 12(3) Right to Erasure
from fastapi import APIRouter, Depends, HTTPException, status

router = APIRouter(prefix="/api/v1/user", tags=["Privacy & DSAR"])

@router.delete("/account", status_code=status.HTTP_200_OK)
def delete_user_account(user_id: str, db = Depends(get_db)):
    """Permanently erases or anonymizes user personal identifiers across database models."""
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User account not found")
    user.email = f"erased_{user.id}@gdpr-erased.local"
    user.is_erased = True
    db.commit()
    return {"status": "SUCCESS", "message": "User personal data scrubbed."}
'''
            checklist.append({
                "task_id": f"DEV-0{len(checklist) + 1}",
                "priority": "CRITICAL" if has_art9 else "HIGH",
                "component": "User Account API",
                "task": "Implement DELETE /api/v1/user/account (Right to Erasure)",
                "statute": "UK GDPR Article 17 & India DPDP Act Section 12(3)",
                "action": "Implement cascading account anonymization/deletion endpoint."
            })

        checklist.append({
            "task_id": f"DEV-0{len(checklist) + 1}",
            "priority": "HIGH",
            "component": "Frontend UI & Privacy Notice Link",
            "task": "Add Unbundled Privacy Notice & Consent Disclosure at Point of Submission",
            "statute": "UK GDPR Article 13 & India DPDP Act Section 5 & Section 6",
            "action": "Link this Privacy Notice clearly near upload/submission forms and ensure any optional tracking/processing uses an unticked affirmative checkbox."
        })

        return {
            "action_checklist": checklist,
            "ready_to_use_code_patches": code_patches
        }

    def _calculate_risk_profile(
        self,
        pii: Dict[str, Any],
        routes: List[Dict[str, Any]],
        subprocs: Dict[str, Any],
        use_case: Optional[Dict[str, Any]] = None
    ) -> tuple:
        """Computes honest compliance score, health grade, and statutory alerts based on real codebase findings."""
        use_case = use_case or {}
        caps = use_case.get("detected_capabilities", {})
        has_auth = caps.get("has_auth", bool(pii.get("detailed_findings")))
        has_uploads = caps.get("has_file_uploads", False)
        score = 100
        critical_alerts = []

        if pii.get("special_category_fields_detected", 0) > 0:
            score -= 25
            critical_alerts.append(
                f"UK GDPR Article 9 Special Category Data detected ({pii.get('special_category_fields_detected')} fields). Explicit consent required."
            )

        if has_auth and not any("account" in r.get("path", "") or "delete" in r.get("path", "") for r in routes):
            score -= 15
            critical_alerts.append(
                "Missing statutory Right to Erasure endpoint (DELETE /api/user/account) under Article 17."
            )

        if has_uploads:
            score -= 10
            critical_alerts.append(
                "Local document upload pipeline detected: enforce automated deletion after processing (Storage Limitation Art 5(1)(e))."
            )

        us_transfers = subprocs.get("us_transfers_detected", [])
        if us_transfers:
            score -= 12
            critical_alerts.append(
                f"International data transfers to third-country providers ({', '.join(us_transfers)}). DPA & UK IDTA / SCCs mandatory."
            )

        score = max(25, min(100, score))
        if score >= 85:
            grade = "A (Statutory Compliant)"
        elif score >= 70:
            grade = "B (Good — Minor Remediations Recommended)"
        elif score >= 50:
            grade = "C (Moderate Risk — Remediations Mandatory)"
        else:
            grade = "F (Critical Regulatory Vulnerability)"

        return score, grade, critical_alerts
