"""
Digital Banking Knowledge Base (3-Page Hardcoded Specification Document)
Domain: FinTech | Subdomain: Digital Banking

This document represents the official Operational, Technical, and Regulatory
Manual for 'ApexDigital Bank' (Version 2026.4).
"""

PAGE_1_TEXT = """
APEX DIGITAL BANK - OPERATIONAL & TECHNICAL SPECIFICATIONS
DOCUMENT ID: ADB-OPS-2026-V4 | CLASSIFICATION: CONFIDENTIAL / REGULATORY
PAGE 1 OF 3: DIGITAL ACCOUNT ONBOARDING, e-KYC & IDENTITY VERIFICATION ARCHITECTURE

1.1 ACCOUNT TIERS AND ELIGIBILITY MATRIX
ApexDigital operates a three-tiered digital account architecture to comply with Federal and International AML/CFT directives:
- Tier 1 (Lite / Basic):
  * Maximum Ledger Balance: $2,500 USD.
  * Daily Cumulative Transfer Limit: $500 USD.
  * International Transfers: Disabled.
  * Permitted Funding: Domestic debit card or instant P2P from existing Apex customers.
  * Eligibility: Valid Government National ID or SSN, basic address confirmation via geo-location lookup.
- Tier 2 (Standard Verified):
  * Maximum Ledger Balance: $50,000 USD.
  * Daily Cumulative Transfer Limit: $10,000 USD.
  * International Transfers: Enabled for outbound ACH and domestic Fedwire; cross-border remittances restricted to select corridors (UK, EU, Canada).
  * Eligibility: Full document biometric check (e-Passport or Real-ID Driver's License) with Proof of Address (utility bill < 90 days old).
- Tier 3 (Enterprise & High Net Worth):
  * Maximum Ledger Balance: Unlimited.
  * Daily Cumulative Transfer Limit: $250,000 USD (individual) / $1,000,000 USD (commercial entity).
  * Supported Rails: Full SWIFT GPI, SEPA Instant, FedNow, RTP with dual-custody approval.
  * Eligibility: Enhanced Due Diligence (EDD), source of wealth verification, and beneficial ownership declaration (UBO > 25%).

1.2 AUTOMATED ONBOARDING PIPELINE & SLA
The onboarding engine (ApexID v3) operates as an asynchronous straight-through processing (STP) pipeline:
- Identity Verification: OCR extraction from physical identity credentials followed by Passive ISO/IEC 30107-3 compliant 3D facial liveness verification.
- AML Sanctions & Watchlist Screening: Real-time query against OFAC, PEP (Politically Exposed Persons), and Interpol red notices. Sanction cache is refreshed every 15 minutes.
- Automated Approval SLA: 92% of all legitimate applicant accounts achieve instant automated straight-through activation in under 45 seconds.
- Manual Compliance Review Triggers:
  * Biometric match confidence falls below 88.5%.
  * Overall Applicant Risk Score exceeds threshold of 68/100.
  * Address distance discrepancy between extracted ID address and mobile GPS telemetry exceeds 150 kilometers.
- Manual review turnaround time: Guaranteed within 4 business hours by Tier-2 Compliance Officers.
""".strip()

PAGE_2_TEXT = """
APEX DIGITAL BANK - OPERATIONAL & TECHNICAL SPECIFICATIONS
DOCUMENT ID: ADB-OPS-2026-V4 | CLASSIFICATION: CONFIDENTIAL / REGULATORY
PAGE 2 OF 3: REAL-TIME PAYMENT RAILS, TRANSACTION CLEARING & FRAUD DETECTION (APEXPAY)

2.1 PAYMENT RAILS & SETTLEMENT ARCHITECTURE
ApexDigital integrates directly into tier-1 payment clearing switches:
- FedNow (Federal Reserve Instant Rail): Available 24/7/365, instant settlement in central bank money. Single transaction limit: $500,000 USD. Outbound processing latency: < 1.2 seconds.
- SEPA Instant (Single Euro Payments Area): Trans-European real-time credit transfer with strict 10-second end-to-end settlement SLA. Currency conversion uses ECB mid-market benchmark with a fixed 0.25% margin.
- RTP (The Clearing House): Real-time gross settlement rail with 24/7 immediate availability for commercial and retail payments up to $1,000,000 USD.
- Internal Peer-to-Peer (ApexInstant): Instant ledger update with zero network fee for transfers between any two ApexDigital accounts.

2.2 TRANSACTION FEE SCHEDULE & INTERCHANGE
- Internal ApexInstant P2P: $0.00 (Free).
- Domestic Outbound FedNow/RTP: 0.15% per transaction (minimum fee: $0.50, capped at maximum fee: $5.00).
- Cross-Border Outbound SWIFT Wire: Flat fee of $18.00 USD plus foreign exchange spread of 0.40%.
- Merchant Interchange Model: ApexDigital card transactions generate interchange revenue shared under a 70/30 split agreement (70% retained by ApexDigital, 30% allocated to the sponsor banking partner).

2.3 NEOSHIELD AI REAL-TIME FRAUD DETECTION
Every inbound and outbound transaction is analyzed in-line by the NeoShield ML engine prior to ledger submission:
- Target Evaluation Latency: Under 18 milliseconds per transaction evaluation.
- High-Risk Velocity Trigger: Any account executing more than 4 outbound transactions within a rolling 10-minute window to newly added unverified beneficiaries is immediately paused for transaction step-up authentication.
- Geo-Velocity Anomaly Rule: If consecutive physical point-of-sale card swipes or mobile payment authorizations occur in geographical locations separated by more than 500 kilometers within a 60-minute window, the card token is suspended automatically.
- Required Step-up Authentication: Enforces cryptographic FIDO2 / WebAuthn biometric push notification to registered hardware security enclave. SMS OTP is explicitly deprecated for Tier 2 and Tier 3 transactions due to SIM-swap vulnerabilities.
""".strip()

PAGE_3_TEXT = """
APEX DIGITAL BANK - OPERATIONAL & TECHNICAL SPECIFICATIONS
DOCUMENT ID: ADB-OPS-2026-V4 | CLASSIFICATION: CONFIDENTIAL / REGULATORY
PAGE 3 OF 3: OPEN BANKING APIS, CORE LEDGER & CUSTOMER DISPUTE RESOLUTION (REG E / PSD2)

3.1 OPEN BANKING APIS & SECURITY PROTOCOLS
ApexDigital exposes secure RESTful Open Banking APIs aligned with FAPI 1.0 Advanced (Financial-grade API) standards:
- Endpoints: Account Information Service (AIS) and Payment Initiation Service (PIS).
- Mutual Authentication: Enforces mutual TLS (mTLS) with X.509 certificates and OAuth 2.0 PKCE client assertions.
- Rate Limiting: 120 requests per minute per authenticated Third-Party Provider (TPP) client_id, with burst allowance up to 180 requests per minute for 10-second spikes.
- Core Banking Ledger: Built on an immutable event-sourced Kafka architecture with PostgreSQL durable ledger storage and in-memory Redis cluster for hot balance queries. Ledgers enforce strict zero-rounding discrepancy with 18 decimal places of precision for currency math.

3.2 DISPUTE RESOLUTION & UNAUTHORIZED TRANSACTION POLICY (REGULATION E)
ApexDigital complies with Consumer Financial Protection Bureau (CFPB) Regulation E (12 CFR Part 1005) and European PSD2 directives for electronic fund transfers:
- Customer Notice Timelines & Liability Limits:
  * Prompt Notification (< 2 business days after learning of unauthorized debit/loss of credentials): Customer maximum liability is capped at $50.00 USD.
  * Delayed Notification (between 2 business days and 60 calendar days of transmittal of the periodic bank statement): Customer maximum liability is capped at $500.00 USD.
  * Extenuating Delay (> 60 calendar days from periodic statement date): Customer bears 100% unlimited liability for subsequent unauthorized transactions occurring after the 60-day threshold.
- Provisional Credit & Investigation Timelines:
  * Standard Investigation Period: Maximum of 10 business days from dispute receipt.
  * Provisional Credit Mandate: If the dispute investigation cannot be resolved within 10 business days, ApexDigital must credit the customer's account for the full disputed amount (plus any charged overdraft fees) while completing the investigation.
  * Extended Investigation Windows: Investigation window may extend up to 45 calendar days for standard domestic disputes, or up to 90 calendar days if the transaction occurred outside the United States, was initiated at a point-of-sale terminal, or occurred within 30 days of initial account opening.
- Resolution Notification: Written notice of determination must be transmitted to the consumer within 3 business days of concluding the investigation.
""".strip()

PAGES = [
    {
        "page_number": 1,
        "title": "Digital Account Onboarding, e-KYC & Identity Verification",
        "content": PAGE_1_TEXT
    },
    {
        "page_number": 2,
        "title": "Real-Time Payment Rails, Transaction Clearing & Fraud Detection",
        "content": PAGE_2_TEXT
    },
    {
        "page_number": 3,
        "title": "Open Banking APIs, Core Ledger & Customer Dispute Resolution",
        "content": PAGE_3_TEXT
    }
]

FULL_DOCUMENT_TEXT = "\n\n" + ("=" * 80) + "\n\n".join([f"--- PAGE {p['page_number']}: {p['title']} ---\n\n{p['content']}" for p in PAGES])
