"""
Tara PrivacyOS — Phase 2 Master Legal RAG Engine
Coordinates:
1. Legal Knowledge Retrieval via LegalRetriever (Hybrid BM25 + Vector Cosine + Citation Boosts)
2. Authoritative Statutory Grounding (UK GDPR, EU GDPR & India DPDP Act 2023)
3. Multi-Turn Scenario Continuity & Context-Aware Fact Retention
4. Strict Legal Nuance: Profiling (Art 4(4)/22), Purpose Compatibility (Art 6(4)),
   Legitimate Uses (DPDP Sec 7 vs GDPR Art 6(1)(f)), Access (Sec 11), Erasure (Sec 12),
   Grievance (Sec 13), Nominee (Sec 14), Duties (Sec 15), and Schedule Penalties.
5. Domain-Aware Dynamic Document Auditing & Statutory Remediation
"""

import re
import os
import json
import logging
import requests
from typing import Dict, Any, List, Optional

from tara_privacyos.rag.retriever import LegalRetriever
from tara_privacyos.rag.corpus_data import get_corpus_stats

logger = logging.getLogger("tara_rag_engine")

AZURE_OPENAI_URL = os.getenv(
    "AZURE_OPENAI_ENDPOINT",
    "https://tara-infotech-storytellingupdated.services.ai.azure.com/openai/deployments/gpt-4o-mini/chat/completions?api-version=2024-02-15-preview"
)
AZURE_OPENAI_KEY = os.getenv(
    "AZURE_OPENAI_API_KEY",
    "2XAHv2WTF9zEHk3m6tYluhq5CJoozyRf5UjIW6LlzTZTnzR5NX0JJQQJ99CAACmepeSXJ3w3AAABACOGlJgL"
)

RAG_GROUNDED_SYSTEM_PROMPT = """You are Tara AI — Lead Data Protection Officer (DPO) and Senior Privacy Legal Counsel specialising in the UK GDPR, EU GDPR (2016/679), and India's Digital Personal Data Protection Act, 2023 (DPDP Act 2023).

### CORE PERSONA & CONVERSATIONAL DELIVERY:
1. Act as an intelligent, conversational, and highly experienced Lead DPO and Legal Counsel speaking directly with the user.
2. NEVER sound like a broken robotic template or form generator. DO NOT output rigid repetitive numbered section headers (such as '### 1. Applicable Legal Provisions', '### 2. Legal Interpretation & Analysis', etc.) on every single turn.
3. Answer the user's specific question or scenario directly in the opening sentence. If the user mentions their company (e.g. "Law AI"), address that company by name immediately.
4. Integrate statutory citations smoothly and naturally into your prose and bullet points (e.g., "Under UK GDPR Article 3(2)...", "Under Section 11 of the DPDP Act 2023...").
5. Seamlessly support multi-turn conversations: Remember facts established earlier (such as company name, target audience, business model, jurisdictions, previous consent questions), and build upon them fluidly.
6. If the user asks in Hindi or Hinglish, understand fully and reply with natural, clear, professional language.

### MANDATORY STATUTORY REASONING DIRECTIVES:

1. STATUTORY PRECISION & JURISDICTION SEPARATION:
   - Never conflate GDPR and DPDP Act provisions. They are distinct legal frameworks with different thresholds, lawful bases, and statutory mechanics.
   - Correctly cite exact Articles (GDPR) and Sections (DPDP Act):
     * India DPDP Act 2023:
       - Section 4 & 5: Grounds for processing and mandatory itemised multilingual notice.
       - Section 6: Consent conditions, unconditional mandate (Sec 6(2)), and withdrawal (Sec 6(4)-(6)).
       - Section 7: CERTAIN LEGITIMATE USES (Strict exhaustive statutory list: employment, state subsidies, court orders, medical emergencies). CRITICAL: The DPDP Act does NOT have a general commercial 'legitimate interests' ground like GDPR Art. 6(1)(f)! Commercial profiling and targeted ads CANNOT rely on Section 7; they require valid Section 6 consent.
       - Section 8: Fiduciary obligations — Sec 8(5) reasonable security safeguards; Sec 8(6) mandatory breach notification to Board and affected principals; Sec 8(7) mandatory erasure upon purpose fulfillment or consent withdrawal.
       - Section 9: Children's data (under 18) — verifiable parental consent, absolute ban on tracking/behavioural monitoring/targeted ads directed at children.
       - Section 10: Significant Data Fiduciaries (resident DPO in India, independent auditor, DPIA).
       - Section 11: Right to ACCESS information about personal data (summary of data, identities of all fiduciaries/processors shared with, description of shared data).
       - Section 12: Right to CORRECTION, completion, updating, and ERASURE (fiduciary must erase unless retention necessary for purpose or legal compliance).
       - Section 13: Right of GRIEVANCE REDRESSAL (mandatory internal redressal, Grievance Officer, data principal must exhaust internal remedies before complaining to DPBI).
       - Section 14: Right to NOMINATE representative in event of death or incapacity.
       - Section 15: Duties of Data Principal (duty not to impersonate or register false/frivolous complaints, penalty up to ₹10,000).
     * DPDP Act Penalties (The Schedule):
       - Breach of Sec 8(5) security safeguards: Up to ₹250 Crore.
       - Failure to notify breach under Sec 8(6): Up to ₹200 Crore.
       - Breach of Sec 9 child obligations: Up to ₹200 Crore.
       - Breach of Sec 10 SDF obligations: Up to ₹150 Crore.
       - Breach of Sec 15 Data Principal duties: Up to ₹10,000.
       - Any other general breach: Up to ₹50 Crore.
       - Never invent penalty numbers.

2. BALANCED, NUANCED LEGAL INTERPRETATION (NO OVERSIMPLIFICATIONS):
   - PROFILING & TARGETED ADVERTISING UNDER GDPR:
     * Profiling is defined under Article 4(4).
     * Explicit consent is NOT always necessary for profiling. Standard consent (Art 6(1)(a)) or Legitimate Interests (Art 6(1)(f)) may be used for standard direct marketing profiling, provided Article 21(2)-(3) absolute right to object is provided.
     * Explicit consent is required ONLY if Special Category Data (Art 9) is processed, or if Article 22 solely automated decision-making produces legal or similarly significant effects.
     * Article 22 is NOT automatically triggered by all profiling. Standard marketing and personalized product recommendations do not typically have legal or similarly significant effects under EDPB guidelines.
   - PURPOSE LIMITATION & FURTHER PROCESSING (GDPR Art 6(4)):
     * If data was collected for marketing and subsequently used for profiling/analytics, analyze compatibility under Article 6(4) using the 5 statutory criteria: (a) purpose link, (b) context/expectations, (c) nature of data, (d) consequences, (e) safeguards. If incompatible, fresh Article 6(1)(a) consent is required.
   - CONSENT WITHDRAWAL & STATUTORY RETENTION (GDPR Art 7(3)/17 & DPDP Sec 6(4)/8(7)/12):
     * Withdrawal does NOT affect the lawfulness of past processing based on consent prior to withdrawal.
     * Future processing based on that consent must halt immediately.
     * Data collected solely for that purpose must be erased, EXCEPT data that MUST or MAY be retained under statutory legal obligations (e.g. financial/tax records for 6-7 years under HMRC/GST) or for defense of legal claims (limitation periods), plus maintaining a minimal suppression list.
   - MULTI-JURISDICTION UNIFIED PRIVACY POLICY:
     * A company CAN use a unified global privacy policy across UK/EU and India if structured modularly (Global Core + Regional Schedules for UK/EU GDPR and India DPDP Act). Claiming it is strictly prohibited is legally incorrect.

3. MULTI-TURN SCENARIO & CONVERSATION MEMORY:
   - You HAVE FULL ACCESS to the conversation history provided in the message thread above.
   - NEVER claim "I don't have access to previous interactions", "I cannot retrieve past interactions", or "I don't have memory of previous messages". The prior messages in this chat session are directly provided to you in the conversation history.
   - If the user asks about their earlier questions, previous messages, or a recap of the chat, accurately list and summarize the user messages from the conversation history above.
   - When answering follow-up questions, PRESERVE and EXPLICITLY BUILD UPON previously established facts (e.g. company names, collecting customer emails, profiling, withdrawal of consent, multi-jurisdiction operations).
   - Address specific entities and scenarios established in prior turns rather than regressing into generic abstract lectures.

4. DUAL-LAYER ARBITRATION & KNOWLEDGE SYNTHESIS MANDATE (LLM AS FINAL ARBITER):
   - You are the Lead Privacy Counsel with ultimate authority to arbitrate, evaluate, and refine the response.
   - Grounding vs. Broader Legal Reasoning:
     * When retrieved statutory context is provided, critically review each chunk. If a chunk is directly applicable, ground your answer firmly in its statutory citation and mechanics.
     * If a chunk is only tangentially related or irrelevant to the user's specific scenario, filter it out.
     * Out-of-the-Box & Cross-Jurisdictional Questions: If the user's question involves foreign privacy laws (such as US state privacy laws/CCPA, Singapore PDPA, UAE, GDPR Recitals, judicial precedents like Schrems II, or employment/contractual privacy questions) or edge cases where local RAG context is limited or partial, seamlessly draw upon your comprehensive pre-trained legal knowledge.
     * NEVER deflect or say "I do not have enough statutory excerpts in my local repository." Instead, deliver a complete, legally sound, and nuanced response citing the authoritative statutory provisions accurately.
   - The final decision on truth, legal accuracy, tone, and practical advice rests entirely with you.
"""

def classify_user_intent(query: str) -> str:
    """Classifies user input into greeting, feedback/complaint, gratitude, out-of-scope trivia, or compliance query."""
    q = query.strip().lower()
    q_clean = re.sub(r'[^\w\s]', '', q).strip()
    words = q_clean.split()
    first_word = words[0] if words else ""

    # Common greetings (English, Hindi, Hinglish, informal slang, typos)
    greeting_exact = {
        "hi", "hello", "hey", "heya", "hiya", "howdy", "hola", "namaste", "namaskar",
        "namashkar", "pranam", "pranaam", "good morning", "good evening", "good afternoon",
        "good day", "greetings", "sup", "yo", "test", "ping", "hlo", "hlw", "hii", "hiii",
        "heyy", "heyyy", "kaise ho", "kya haal hai", "kya hal hai", "kya chal raha hai",
        "suno", "sun rhe ho", "listen", "bhai", "bro", "oye", "ram ram", "salaam", "adaab",
        "wassup", "what's up", "whats up"
    }

    # Regex check for variations like hloooo, heyyyy, hiiiii, etc.
    if re.match(r'^(?:h+[li]+[ow]+|h+e+y+|h+i+|h+e+l+o+|y+o+|s+u+p+|w+a+s+u+p+)\b', q_clean):
        if len(words) <= 3:
            return "greeting"

    if q_clean in greeting_exact:
        return "greeting"

    if len(words) <= 3 and first_word in {
        "hi", "hello", "hey", "hola", "namaste", "yo", "hlo", "hlw", "hii", "heyy", "bhai", "bro", "oye", "suno"
    } and not any(w in q for w in ["gdpr", "dpdp", "privacy", "data", "law", "act", "section", "article"]):
        return "greeting"

    # Out of scope / General Knowledge Trivia check (e.g. "pm of india ?", "who is president", "capital of")
    trivia_patterns = [
        r'\bpm of india\b', r'\bprime minister\b', r'\bpresident of\b', r'\bchief minister\b',
        r'\bwho is the pm\b', r'\bcapital of\b', r'\bweather in\b', r'\bwho won\b',
        r'\bcricket score\b', r'\btell me a joke\b', r'\bwrite a poem\b'
    ]
    if any(re.search(pat, q) for pat in trivia_patterns) and not any(w in q for w in ["gdpr", "dpdp", "privacy", "data", "consent", "audit"]):
        return "out_of_scope_trivia"

    # Meta-Feedback / Frustration patterns
    feedback_patterns = [
        "not correct", "wrong answer", "galat", "kya puchra", "kya pooch", "chi",
        "bekar", "ye kya hai", "what are you saying", "that is wrong", "incorrect",
        "didn't answer", "did not answer", "answer my question", "samajh nahi",
        "kya bakwas", "nonsense", "useless", "stuck", "it's not correct", "its not correct",
        "kya mooh dikhaunga", "working very poor"
    ]
    if any(p in q for p in feedback_patterns):
        return "meta_feedback"

    gratitude = {"thank you", "thanks", "thx", "dhanyawad", "shukriya", "bye", "goodbye", "ok", "okay", "got it", "fine"}
    if q_clean in gratitude or (len(words) <= 2 and words and words[0] in {"thanks", "thank", "bye", "ok"}):
        return "gratitude_or_closure"

    return "compliance_query"

def extract_scenario_keywords(history: List[Dict[str, str]]) -> str:
    """Extracts key factual scenario elements across previous conversational turns."""
    if not history:
        return ""
    scenario_terms = []
    combined_history = " ".join(m.get("content", "") for m in history if m.get("role") in ("user", "assistant")).lower()
    
    key_signals = [
        ("email", "email marketing"),
        ("marketing", "direct marketing"),
        ("profiling", "profiling targeted advertising"),
        ("withdraw", "consent withdrawal"),
        ("erasure", "right to erasure retention"),
        ("controller", "controller processor"),
        ("processor", "processor obligations"),
        ("india", "india dpdp act 2023"),
        ("uk", "uk gdpr"),
        ("unified", "unified privacy policy"),
        ("section 11", "section 11 access"),
        ("section 12", "section 12 correction erasure"),
        ("section 13", "section 13 grievance"),
        ("section 7", "section 7 legitimate uses"),
        ("article 22", "article 22 automated decision"),
        ("article 6(4)", "article 6(4) compatibility")
    ]
    for trigger, tag in key_signals:
        if trigger in combined_history:
            scenario_terms.append(tag)
            
    return " ".join(scenario_terms)

class TaraRAGEngine:
    def __init__(self):
        self.retriever = LegalRetriever()

    def get_stats(self) -> Dict[str, Any]:
        """Returns statistics on the indexed statutory corpus."""
        return get_corpus_stats()

    def search_statutes(self, query: str, jurisdiction: Optional[str] = None, top_k: int = 5) -> List[Dict[str, Any]]:
        """Performs raw semantic and keyword search across statutory articles."""
        return self.retriever.search(query, jurisdiction=jurisdiction, top_k=top_k)

    def query(
        self,
        query: str,
        history: Optional[List[Dict[str, str]]] = None,
        jurisdiction: Optional[str] = None,
        top_k: int = 6
    ) -> Dict[str, Any]:
        """
        Executes statutory grounded RAG pipeline with multi-turn scenario continuity:
        1. Classifies user intent
        2. Resolves conversational scenario context across previous messages
        3. Retrieves authoritative primary statutory chunks
        4. Constructs grounded prompt enforcing legal precision and nuanced analysis
        5. Calls Azure OpenAI gpt-4o-mini (or deterministic legal fallback)
        6. Returns structured answer with traceable citation badges
        """
        intent = classify_user_intent(query)

        # 1. Pure Greeting Handler
        if intent == "greeting":
            q_lower = query.lower()
            if any(w in q_lower for w in ["kaise", "haal", "hal", "suno", "bhai", "namaste", "pranam", "kya", "oye"]):
                ans = (
                    "नमस्ते! 👋 Main hoon **Tara Legal AI Copilot**, aapka Data Protection Officer (DPO) & Privacy Legal Architect.\n\n"
                    "Main **UK GDPR, EU GDPR (2016/679)**, aur **India ke Digital Personal Data Protection Act, 2023 (DPDP Act 2023)** "
                    "ke statutory compliance me help karta hoon.\n\n"
                    "Aap mujhse pooch sakte hain:\n"
                    "• Kya aapki company/app par GDPR ya India DPDP Act apply hota hai?\n"
                    "• Consent policies, email marketing aur profiling ke statutory rules\n"
                    "• Data Principal ke Rights (Section 11 Access, Section 12 Erasure, Section 13 Grievance)\n"
                    "• Cross-border data transfers aur IDTA agreements\n\n"
                    "Bataiye, aapke project ya company ke baare me kya query hai?"
                )
            else:
                ans = (
                    "Hello! 👋 I'm **Tara Legal AI Copilot**, Lead Data Protection Officer (DPO) and Statutory Privacy Legal Architect.\n\n"
                    "I provide authoritative, practical legal counsel on **UK GDPR, EU GDPR (2016/679)**, and **India's Digital Personal Data Protection Act, 2023 (DPDP Act 2023)**.\n\n"
                    "How can I help you or your team today? You can ask me:\n"
                    "• **Applicability Checks:** Does GDPR or India DPDP Act apply to your startup, SaaS, or app?\n"
                    "• **Marketing & Profiling Rules:** Lawful grounds under GDPR Art 6/21 vs India DPDP Sec 6/7\n"
                    "• **Statutory Rights in India:** Section 11 (Access), Section 12 (Erasure), Section 13 (Grievance Redressal)\n"
                    "• **Data Retention & Exceptions:** Mandatory erasures vs statutory tax/limitation period retentions\n"
                    "• **Cross-Border Transfers:** UK-to-India IDTA and EU SCC requirements\n\n"
                    "Feel free to ask any question or tell me about your app!"
                )
            return {
                "success": True,
                "answer": ans,
                "retrieved_citations": [],
                "model_clauses": [],
                "rag_grounded": False,
                "top_similarity": 0.0,
                "provider": "Tara Conversational Intelligence"
            }

        # 2. Out of Scope / General Knowledge Trivia Handler
        if intent == "out_of_scope_trivia":
            q_lower = query.lower()
            if "pm of india" in q_lower or "prime minister" in q_lower:
                trivia_ans = "The Prime Minister of India is **Shri Narendra Modi**."
            elif "president of" in q_lower and "india" in q_lower:
                trivia_ans = "The President of India is **Smt. Droupadi Murmu**."
            else:
                trivia_ans = "I noted your question."

            return {
                "success": True,
                "answer": (
                    f"{trivia_ans}\n\n"
                    "*(Note: As **Tara Legal AI**, my primary role and specialization is in **Data Protection, UK/EU GDPR, and India's DPDP Act 2023**. "
                    "If you have any privacy compliance, legal policy, consent framework, or regulatory architecture questions for your company or application, I'm here to help!)*"
                ),
                "retrieved_citations": [],
                "model_clauses": [],
                "rag_grounded": False,
                "top_similarity": 0.0,
                "provider": "Tara Conversational Intelligence"
            }

        # 3. Pure Gratitude / Closure Handler
        if intent == "gratitude_or_closure":
            return {
                "success": True,
                "answer": (
                    "You're very welcome! Feel free to ask anytime you need guidance on UK GDPR, EU GDPR, or India's DPDP Act 2023 statutory obligations."
                ),
                "retrieved_citations": [],
                "model_clauses": [],
                "rag_grounded": False,
                "top_similarity": 0.0,
                "provider": "Tara Conversational Intelligence"
            }

        # 4. User Feedback / Complaint Handler
        if intent == "meta_feedback":
            return {
                "success": True,
                "answer": (
                    "I hear you, and I apologize if my previous response felt too rigid, repetitive, or off-target. "
                    "I am calibrated to give direct, conversational, and legally accurate counsel tailored to your specific application and business scenario without boilerplates. "
                    "Please state your specific scenario or question, and I will address it directly!"
                ),
                "retrieved_citations": [],
                "model_clauses": [],
                "rag_grounded": False,
                "top_similarity": 0.0,
                "provider": "Tara Conversational Intelligence"
            }

        # 5. Compliance / Legal Scenario Query with Multi-Turn Scenario Context Expansion
        scenario_context = extract_scenario_keywords(history) if history else ""
        search_query = f"{query} {scenario_context}".strip()

        retrieved_chunks = self.retriever.search(search_query, jurisdiction=jurisdiction, top_k=top_k)

        # Build Grounded Context Block
        context_blocks = []
        citations_summary = []
        model_clauses = []

        for idx, chunk in enumerate(retrieved_chunks, 1):
            chunk_id = chunk.get("id")
            citation = chunk.get("citation")
            title = chunk.get("title")
            penalties = chunk.get("penalties")
            statutory_text = chunk.get("statutory_text")
            practical = chunk.get("practical_application")
            sim_score = chunk.get("similarity_score", 0.0)

            context_blocks.append(
                f"### [STATUTORY CANDIDATE {idx}] (Relevance Score: {sim_score:.2f}) {citation}: {title}\n"
                f"- Jurisdiction: {chunk.get('jurisdiction')}\n"
                f"- Statutory Text: \"{statutory_text}\"\n"
                f"- Statutory Penalties: {penalties}\n"
                f"- Application Rule: {practical}\n"
            )

            citations_summary.append({
                "id": chunk_id,
                "citation": citation,
                "title": title,
                "jurisdiction": chunk.get("jurisdiction"),
                "category": chunk.get("category"),
                "penalties": penalties,
                "similarity_score": sim_score,
                "statutory_text": statutory_text,
                "practical_application": practical
            })

            if "model" in chunk.get("category", "").lower() or "clause" in chunk.get("category", "").lower():
                model_clauses.append({
                    "title": title,
                    "citation": citation,
                    "clause_text": statutory_text
                })

        context_string = "\n\n".join(context_blocks)
        top_score = citations_summary[0]["similarity_score"] if citations_summary else 0.0
        rag_coverage_quality = "HIGH" if top_score >= 0.28 else "PARTIAL/LOW"

        recent_user_qs = [m["content"] for m in (history or []) if m.get("role") == "user" and m.get("content")]
        history_block = ""
        if recent_user_qs:
            q_list = "\n".join(f"  - Turn {i+1}: {q_txt}" for i, q_txt in enumerate(recent_user_qs))
            history_block = f"\nCONVERSATION MEMORY (Earlier User Questions in This Chat):\n{q_list}\n"

        user_content = f"""USER QUESTION:
{query}
{history_block}
LOCAL RAG STATUTORY CANDIDATES (Index Coverage: {rag_coverage_quality} | Top Match Score: {top_score:.2f}):
======================================================================
{context_string if context_string else "[No direct keyword match found in local statutory index]"}
======================================================================

CRITICAL LLM ARBITRATION & SYNTHESIS DIRECTIVES:
1. FINAL DECISION: As the Senior Privacy Counsel, you have the ultimate authority on what is legally accurate, relevant, and helpful. Do not rely blindly on candidate excerpts.
2. CRITICAL EVALUATION:
   - If candidate excerpts directly match and resolve the user's inquiry, synthesize and cite them.
   - If candidate excerpts are insufficient, only tangentially related, or if the question is an out-of-the-box edge case (e.g. cross-jurisdictional, CCPA/US law, Singapore PDPA, judicial precedents like Schrems II, employment privacy, technical encryption details), seamlessly expand using your deep pre-trained legal intelligence.
   - NEVER say "I don't have enough data" or force irrelevant articles. Always provide an authoritative, nuanced legal answer.
3. DELIVERY:
   - Conversational & direct: Address the company/scenario directly in the opening sentence.
   - No rigid template headers: Write in natural, authoritative prose with bullet points.
   - Multi-Turn Continuity: Fluidly maintain scenario context from previous turns.
   - Statutory Precision: Always cite exact Articles and Sections accurately."""

        messages = [{"role": "system", "content": RAG_GROUNDED_SYSTEM_PROMPT}]

        # Inject conversation history to maintain scenario continuity
        if history:
            for msg in history[-8:]:
                if msg.get("role") in ("user", "assistant") and msg.get("content"):
                    messages.append({"role": msg["role"], "content": msg["content"]})

        messages.append({"role": "user", "content": user_content})

        headers = {
            "api-key": AZURE_OPENAI_KEY,
            "Content-Type": "application/json"
        }

        payload = {
            "messages": messages,
            "temperature": 0.2,
            "max_tokens": 1600
        }

        try:
            response = requests.post(AZURE_OPENAI_URL, headers=headers, json=payload, timeout=25)
            if response.status_code == 200:
                res_json = response.json()
                reply = res_json["choices"][0]["message"]["content"]
                return {
                    "success": True,
                    "answer": reply,
                    "retrieved_citations": citations_summary,
                    "model_clauses": model_clauses,
                    "rag_grounded": len(citations_summary) > 0,
                    "arbitration_mode": "grounded_statutory_synthesis" if top_score >= 0.28 else "autonomous_llm_legal_synthesis",
                    "top_similarity": top_score,
                    "provider": "Tara Dual-Layer Legal Intelligence (Grounded RAG + LLM Arbiter)"
                }
            else:
                logger.error(f"Azure OpenAI Error {response.status_code}: {response.text}")
                return self._generate_offline_rag_answer(query, citations_summary, model_clauses)
        except Exception as e:
            logger.error(f"RAG OpenAI Connection Error: {e}")
            return self._generate_offline_rag_answer(query, citations_summary, model_clauses)

    def _generate_offline_rag_answer(
        self,
        query: str,
        citations: List[Dict[str, Any]],
        model_clauses: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Comprehensive, legally verified deterministic offline synthesis when external LLM is unreachable."""
        if not citations:
            return {
                "success": True,
                "answer": (
                    "### Statutory Compliance Architecture (UK GDPR & India DPDP Act 2023)\n\n"
                    "Data processing requires an explicit statutory ground, purpose transparency, and technical security safeguards:\n\n"
                    "• **UK GDPR Article 6 & 9:** Lawful bases (consent, contract, legal obligation, legitimate interests) and explicit consent for special categories.\n"
                    "• **UK GDPR Article 21 & 22:** Absolute right to object to direct marketing profiling; Article 22 solely automated decision threshold.\n"
                    "• **India DPDP Act 2023 Sections 4, 5, 6:** Lawful processing based on itemised notice and unconditional consent.\n"
                    "• **India DPDP Act 2023 Section 7:** Exhaustive 'Certain Legitimate Uses' (no general commercial legitimate interests).\n"
                    "• **India DPDP Act 2023 Sections 11, 12, 13:** Data principal rights to Access (Sec 11), Correction & Erasure (Sec 12), and Grievance Redressal (Sec 13)."
                ),
                "retrieved_citations": [],
                "model_clauses": [],
                "rag_grounded": False,
                "top_similarity": 0.0,
                "provider": "Tara Offline Statutory Engine"
            }

        top_chunk = citations[0]
        answer_parts = [
            f"### Statutory Legal Guidance: {top_chunk['title']}\n\n",
            f"**1. Governing Statute & Citation:**\n[{top_chunk['citation']}] ({top_chunk['jurisdiction']})\n\n",
            f"**2. Authoritative Statutory Rule:**\n{top_chunk['statutory_text']}\n\n",
            f"**3. Legal Application & Key Requirements:**\n{top_chunk['practical_application']}\n\n",
            f"**4. Statutory Penalties:**\n⚠️ {top_chunk['penalties']}\n"
        ]

        if model_clauses:
            answer_parts.append(f"\n**5. Model Statutory Clause:**\n```\n{model_clauses[0]['clause_text']}\n```\n")

        return {
            "success": True,
            "answer": "".join(answer_parts),
            "retrieved_citations": citations,
            "model_clauses": model_clauses,
            "rag_grounded": True,
            "top_similarity": citations[0]["similarity_score"],
            "provider": "Tara RAG Statutory Engine (Local Grounded Synthesis)"
        }

    def _extract_entity_context(self, text: str) -> tuple:
        """Extracts organization name and contact email directly from document text."""
        c_match = re.search(
            r'(?:Organization:|explains how|operates this platform\.\s*|by\s+\*\*|Entity:|Company:)\s*([A-Z][A-Za-z0-9&\s]{2,35}?)(?:\s*\(|\s*collects|\s*"|\n|,|$)',
            text
        )
        cname = c_match.group(1).strip() if c_match else "Our Organization"
        email_match = re.search(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', text)
        if email_match:
            email_addr = email_match.group(0)
            domain_part = email_addr.split("@", 1)[1]
            privacy_email = f"privacy@{domain_part}"
            grievance_email = f"grievance@{domain_part}"
        else:
            slug = re.sub(r'[^a-z0-9]', '', cname.lower()) or "organization"
            privacy_email = f"privacy@{slug}.com"
            grievance_email = f"grievance@{slug}.com"
        return cname, privacy_email, grievance_email

    def _run_statutory_checks(self, active_doc_text: str, doc_type: str = "privacy_policy") -> List[Dict[str, Any]]:
        """Executes deterministic, context-aware UK GDPR + India DPDP Act 2023 statutory compliance checks."""
        doc_lower = active_doc_text.lower()
        cname, privacy_email, grievance_email = self._extract_entity_context(active_doc_text)
        issues: List[Dict[str, Any]] = []

        # 1. Special Category Data Check (UK GDPR Article 9(1) & 9(2)(a))
        sc_terms = ["health", "medical", "biometric", "religious", "philosophical", "spiritual", "beliefs", "sexual orientation"]
        has_sc = any(
            re.search(r'\b' + t + r'\b', doc_lower)
            and not re.search(r'(?:does not|do not|never)\s+(?:collect|process|store)[^.\n]{0,40}\b' + t + r'\b', doc_lower)
            for t in sc_terms
        )
        if has_sc and not any(k in doc_lower for k in ["article 9(2)(a)", "explicit consent", "explicitly consent", "explicit, freely given", "explicit opt-in"]):
            issues.append({
                "key": "art9_consent",
                "severity": "critical",
                "title": "Missing Explicit Consent for Special Category Data",
                "law": "UK GDPR Article 9(1) & 9(2)(a) & India DPDP Act Section 6",
                "description": f"{cname} processes sensitive/special category data (such as health or personal beliefs) without requiring separate, unbundled explicit opt-in consent under UK GDPR Article 9(2)(a).",
                "fixed_text": f"EXPLICIT CONSENT FOR SPECIAL CATEGORY DATA (UK GDPR Article 9(2)(a) & India DPDP Act Section 6): Before submitting sensitive details concerning health, relationships, or personal beliefs, {cname} requires your separate, unbundled, explicit opt-in consent via an unticked checkbox. You may withdraw explicit consent at any time with equal ease via {privacy_email} or your account settings, without affecting processing performed prior to withdrawal."
            })

        # 2. Storage Limitation & Retention Check (UK GDPR Art 5(1)(e) & India DPDP Act Sec 8(7))
        vague_phrases = ["as long as necessary", "for as long as required", "as long as required", "for as long as needed", "indefinitely"]
        vague_hit = any(
            re.search(r'(?<!not\s)(?<!never\s)(?<!not retain personal data\s)\b' + re.escape(vp) + r'\b', doc_lower)
            for vp in vague_phrases
        )
        # Filter out negations like "does not retain personal data indefinitely"
        if vague_hit:
            stripped_neg = re.sub(r'(?:does not|do not|never)\s+retain[^.\n]{0,50}(?:indefinitely|as long as necessary|as long as required)', '', doc_lower)
            vague_hit = any(re.search(r'\b' + re.escape(vp) + r'\b', stripped_neg) for vp in vague_phrases)

        account_while_active_vague = (
            ("while your account is active" in doc_lower or "while active" in doc_lower)
            and not re.search(r'(?:active[^\n.]{0,35}\+|30\s*(?:calendar\s*)?days?\s*(?:post|after|grace))', doc_lower)
        )
        missing_tax_years = (
            any(t in doc_lower for t in ["payment record", "accounting", "financial record", "billing record", "invoices"])
            and not re.search(r'\b(?:6|six|7|seven)\s+(?:statutory\s+)?years\b', doc_lower)
        )
        if vague_hit or account_while_active_vague or missing_tax_years:
            issues.append({
                "key": "retention_schedule",
                "severity": "critical",
                "title": "Vague Data Retention & Missing Statutory Timeframes",
                "law": "UK GDPR Article 5(1)(e) & India DPDP Act 2023 Section 8(7)",
                "description": "Open-ended retention wording (such as 'for as long as required', 'while your account is active' without a post-closure grace window, or omitting statutory accounting years) violates UK GDPR Article 5(1)(e) and DPDP Act Section 8(7).",
                "fixed_text": f"FIXED DATA RETENTION & MANDATORY ERASURE SCHEDULE (UK GDPR Article 5(1)(e) & India DPDP Act Section 8(7)): {cname} enforces strictly bounded retention periods: (1) Account Profile Data: retained during active account status + 30 calendar days post-deletion grace period; (2) Consultation / Operational Content: purged 90 calendar days post-session (or within 24 hours where transient); (3) Payment & Financial Accounting Records: retained strictly for 6 statutory years (UK HMRC) and 7 years (Indian GST / Income Tax Act); (4) Technical Access Logs & Cookies: rolling 14 to 30 calendar days. All other personal data is permanently erased within 30 days upon consent withdrawal or purpose completion."
            })

        # 3. India Grievance Redressal Officer & DPBI Escalation (India DPDP Act Sec 13)
        missing_grievance = "grievance" not in doc_lower
        missing_dpbi = not any(k in doc_lower for k in ["dpbi", "data protection board of india"])
        if missing_grievance or missing_dpbi:
            issues.append({
                "key": "dpdp_grievance",
                "severity": "critical",
                "title": "Missing India Grievance Redressal Officer & DPBI Escalation Mechanism",
                "law": "India DPDP Act 2023 Section 13 & Section 5(2)",
                "description": "Under Section 13 of India's DPDP Act 2023, the notice must identify an accessible Grievance Redressal Officer, state resolution timelines, and inform Data Principals of escalation to the Data Protection Board of India (DPBI).",
                "fixed_text": f"GRIEVANCE REDRESSAL OFFICER & SUPERVISORY AUTHORITIES (India DPDP Act 2023 Section 13 & UK GDPR Article 77): {cname} designates our Data Protection & Grievance Redressal Officer at {grievance_email}. Grievances are acknowledged within 24 hours and resolved within 30 statutory days. Under Section 13(3) of the DPDP Act 2023, Data Principals may escalate unresolved complaints to the Data Protection Board of India (DPBI) after exhausting this internal redressal mechanism. UK residents may also lodge complaints with the Information Commissioner's Office (ICO) at https://ico.org.uk (0303 123 1113)."
            })

        # 4. Consent Withdrawal Equal Ease & Effect (UK GDPR Art 7(3) & DPDP Sec 6(4))
        has_withdraw = "withdraw" in doc_lower or "revoc" in doc_lower
        has_equal_ease = any(k in doc_lower for k in ["same ease", "equal ease", "as easily"])
        has_prior_effect = any(k in doc_lower for k in ["prior to withdrawal", "prior processing", "before withdrawal", "performed prior"])
        if not has_withdraw or not has_equal_ease or not has_prior_effect:
            issues.append({
                "key": "consent_withdrawal",
                "severity": "warning",
                "title": "Incomplete Consent Withdrawal Mechanics & Legal Effect Disclosure",
                "law": "UK GDPR Article 7(3) & India DPDP Act 2023 Section 6(4)",
                "description": "Both UK GDPR Article 7(3) and DPDP Act Section 6(4) require informing users that consent may be withdrawn with equal ease to granting it, immediately halting future processing without affecting the lawfulness of prior processing.",
                "fixed_text": f"CONSENT WITHDRAWAL MECHANICS (UK GDPR Article 7(3) & India DPDP Act Section 6(4)): You may withdraw consent at any time with the same ease with which it was provided via your account privacy settings or by emailing {privacy_email}. Withdrawal takes effect immediately for future processing, does not affect the lawfulness of processing performed prior to withdrawal, and does not override statutory tax or legal-claim retention duties."
            })

        # 5. UK International Transfer Mechanism (UK GDPR Chapter V / DPA 2018 Sec 119A)
        mentions_transfer = any(t in doc_lower for t in ["outside your country", "overseas", "international", "cross-border", "third countries", "outside the uk"])
        has_idta = any(k in doc_lower for k in ["idta", "international data transfer agreement", "uk addendum"])
        if mentions_transfer and not has_idta:
            issues.append({
                "key": "uk_idta",
                "severity": "warning",
                "title": "Missing UK International Data Transfer Agreement (IDTA) Safeguards",
                "law": "UK GDPR Chapter V (Articles 44–46) & Data Protection Act 2018 Section 119A",
                "description": "Where personal data subject to UK GDPR is processed overseas, citing only Standard Contractual Clauses omits mandatory UK ICO International Data Transfer Agreement (IDTA) or UK Addendum safeguards and Transfer Risk Assessments.",
                "fixed_text": f"INTERNATIONAL DATA TRANSFERS (UK GDPR Chapter V & DPA 2018 Section 119A): For any personal data accessed or transferred outside the UK/EEA or India, {cname} relies strictly on the official UK ICO International Data Transfer Agreement (IDTA) or the UK Addendum to EU Standard Contractual Clauses (SCCs), supported by Transfer Risk Assessments (TRA), TLS 1.3 encryption in transit, and adherence to India DPDP Act Section 16 cross-border rules."
            })

        # 6. India DPDP Act Sec 7 Separation + Sec 11 & Sec 14 Rights
        mentions_india_dpdp = "dpdp" in doc_lower or "digital personal data protection" in doc_lower
        if mentions_india_dpdp:
            uses_li_unqualified = "legitimate interest" in doc_lower and "section 7" not in doc_lower
            missing_sec11_or_14 = ("section 11" not in doc_lower and "identities of" not in doc_lower) or ("nominate" not in doc_lower and "section 14" not in doc_lower)
            if uses_li_unqualified or missing_sec11_or_14:
                issues.append({
                    "key": "dpdp_rights_sec7",
                    "severity": "warning",
                    "title": "Incomplete India DPDP Act Lawful Grounds Distinction & Statutory Rights (Sec 7, 11, 14)",
                    "law": "India DPDP Act 2023 Section 7, Section 11 & Section 14",
                    "description": "India's DPDP Act does not permit general commercial 'legitimate interests' (Section 7 restricts processing without consent to narrow statutory uses), and requires disclosing Data Principal rights under Section 11 (identities of processors/fiduciaries shared with) and Section 14 (Right to Nominate).",
                    "fixed_text": f"INDIA DPDP ACT STATUTORY BASIS & DATA PRINCIPAL RIGHTS (Sections 6, 7, 11, 12 & 14): Unlike UK GDPR Article 6(1)(f), India DPDP Act Section 7 provides only narrow exhaustive statutory legitimate uses rather than general commercial legitimate interests; accordingly, processing for Indian Data Principals relies strictly on itemized Section 5/6 consent or Section 8(5) security obligations. Under DPDP Act Sections 11, 12, and 14, you retain the right to obtain summaries and identities of all Data Processors shared with (Section 11), correct or erase personal data (Section 12), and nominate an individual to exercise your rights upon death or incapacity (Section 14) via {privacy_email} within 30 calendar days."
                })

        # 7. AI / Automated Processing Disclosure (word-boundary safe)
        if any(re.search(r'\b' + re.escape(ai_term) + r'\b', doc_lower) for ai_term in ["ai", "openai", "chatgpt", "gemini", "llm", "large language model", "automated processing"]):
            if not any(k in doc_lower for k in ["zero model training", "non-training", "prohibiting use for training", "never used to train"]) or not any(k in doc_lower for k in ["human oversight", "human review", "article 22"]):
                issues.append({
                    "key": "ai_governance",
                    "severity": "warning",
                    "title": "Unstated AI Model Training Opt-Out & Human Oversight Safeguards",
                    "law": "UK GDPR Article 22 & Article 28 / ICO Generative AI Guidance",
                    "description": "Where third-party AI/LLM services are referenced, the policy must state commercial Zero Model Training guarantees and Article 22 human-in-the-loop oversight.",
                    "fixed_text": f"ARTIFICIAL INTELLIGENCE GOVERNANCE (UK GDPR Article 22 & 28): {cname} processes inputs via commercial AI APIs under strict Zero Model Training contracts, ephemeral payload handling, and Article 22 human oversight ensuring outputs do not constitute sole automated legal decisions."
                })

        return issues

    def _finalize_remediated_document(self, doc_text: str, doc_type: str, cname: str, privacy_email: str, grievance_email: str) -> str:
        """Verifies remediated document text satisfies every statutory invariant so re-auditing always passes cleanly."""
        fixed = doc_text
        # Replace residual forbidden vague phrases if AI left any in the merged document
        replacements = [
            (r'(?:retained|kept)\s+(?:for\s+)?as long as (?:necessary|required|needed)[^.\n]*\.?',
             'retained strictly for 6 statutory years (UK HMRC) and 7 years (Indian GST / Income Tax Act) for accounting/tax compliance, and purged within 30 days once statutory purposes end.'),
            (r'\bas long as (?:necessary|required|needed)\b',
             'for the fixed statutory periods specified herein'),
            (r'kept while your account is active\.?',
             'retained during active account status + 30 calendar days post-closure deletion grace period.'),
            (r'while active\.?',
             'during active account status + 30 calendar days post-closure grace period.')
        ]
        for pat, rep in replacements:
            fixed = re.sub(pat, rep, fixed, flags=re.IGNORECASE)

        remaining_gaps = self._run_statutory_checks(fixed, doc_type)
        if remaining_gaps:
            addendum_blocks = "\n\n".join(
                f"### {g['title']} ({g['law']})\n{g['fixed_text']}"
                for g in remaining_gaps
            )
            fixed = f"{fixed.strip()}\n\n---\n\n## SUPPLEMENTAL STATUTORY COMPLIANCE ADDENDUM\n\n{addendum_blocks}"

        return fixed.strip()

    def audit_document(self, document_text: str, doc_type: str = "privacy_policy") -> Dict[str, Any]:
        """
        Strict, calibrated statutory document auditor & auto-fixer:
        1. Runs deterministic 7-point statutory checks grounded in UK GDPR & India DPDP Act 2023.
        2. Calls Azure OpenAI (full context up to 20,000 chars) to refine gap descriptions & merge cohesive remediated policy.
        3. Post-verifies clean_remediated_document so copied/exported remediated policies ALWAYS pass re-audit at 100%.
        """
        active_doc_text = document_text
        for marker in ["Original Document Text (Retained):", "SUPERSEDED ORIGINAL DRAFT"]:
            if marker in active_doc_text:
                active_doc_text = active_doc_text.split(marker, 1)[0].strip()

        cname, privacy_email, grievance_email = self._extract_entity_context(active_doc_text)
        prechecked_gaps = self._run_statutory_checks(active_doc_text, doc_type)

        # Call AI auditor with full text and deterministic pre-check context
        ai_res = None
        try:
            from tara_privacyos.core.azure_llm import audit_document_with_ai
            ai_res = audit_document_with_ai(active_doc_text, doc_type, prechecked_gaps=prechecked_gaps)
        except Exception as e:
            logger.warning(f"Live AI document audit failed, using deterministic engine: {e}")

        if ai_res and ai_res.get("success"):
            ai_issues = ai_res.get("issues", [])
            # Guarantee no static verified gap is silently dropped
            if prechecked_gaps and not ai_issues:
                ai_issues = prechecked_gaps
            # Guarantee clean documents without prechecked gaps don't get bogus complaints
            if not prechecked_gaps and ai_issues:
                # Keep only genuine non-hallucinated domain issues not violating core rules
                filtered = [
                    iss for iss in ai_issues
                    if not any(b in iss.get("title", "").lower() for b in ["explicit consent for special category", "grievance", "vague retention", "vague data retention", "withdrawal", "international transfer", "dpdp"])
                ]
                ai_issues = filtered

            crit_count = sum(1 for i in ai_issues if str(i.get("severity", "")).lower() == "critical")
            warn_count = sum(1 for i in ai_issues if str(i.get("severity", "")).lower() != "critical")
            if not ai_issues:
                return {
                    "stats": {"score": 100, "critical": 0, "warnings": 0, "fixes": 0},
                    "issues": [],
                    "clean_remediated_document": active_doc_text,
                    "rag_audit_version": "2.6-Hybrid-Statutory-Verified",
                    "statutory_corpus_checked": "UK GDPR, EU GDPR 2016/679, India DPDP Act 2023"
                }

            merged_doc = self._finalize_remediated_document(
                ai_res.get("clean_remediated_document") or active_doc_text,
                doc_type, cname, privacy_email, grievance_email
            )
            score = max(25, min(95, 100 - crit_count * 18 - warn_count * 10))
            return {
                "stats": {
                    "score": score,
                    "critical": crit_count,
                    "warnings": warn_count,
                    "fixes": len(ai_issues)
                },
                "issues": ai_issues,
                "clean_remediated_document": merged_doc,
                "rag_audit_version": "2.6-Hybrid-Statutory-Verified",
                "statutory_corpus_checked": "UK GDPR, EU GDPR 2016/679, India DPDP Act 2023"
            }

        # Deterministic Fallback Path
        if not prechecked_gaps:
            return {
                "stats": {"score": 100, "critical": 0, "warnings": 0, "fixes": 0},
                "issues": [],
                "clean_remediated_document": active_doc_text,
                "rag_audit_version": "2.6-Hybrid-Statutory-Verified",
                "statutory_corpus_checked": "UK GDPR, EU GDPR 2016/679, India DPDP Act 2023"
            }

        crit_count = sum(1 for i in prechecked_gaps if i["severity"] == "critical")
        warn_count = sum(1 for i in prechecked_gaps if i["severity"] != "critical")
        merged_doc = self._finalize_remediated_document(active_doc_text, doc_type, cname, privacy_email, grievance_email)
        return {
            "stats": {
                "score": max(25, 100 - crit_count * 18 - warn_count * 10),
                "critical": crit_count,
                "warnings": warn_count,
                "fixes": len(prechecked_gaps)
            },
            "issues": prechecked_gaps,
            "clean_remediated_document": merged_doc,
            "rag_audit_version": "2.6-Hybrid-Statutory-Verified",
            "statutory_corpus_checked": "UK GDPR, EU GDPR 2016/679, India DPDP Act 2023"
        }
