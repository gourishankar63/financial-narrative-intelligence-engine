# Supported Extraction Labels

This document provides the reference of all entity labels supported by the FinBERT Hybrid Information Extraction System.

The extraction pipeline combines **Neural Sequence Labeling (FinBERT NER / ONNX)** with a **Deterministic Regex Engine (43 Rules)** and **Rule-Based Context Post-Processing** to achieve high recall on unstructured text and zero false-positives on structured banking telemetry (ISO 20022, SWIFT MT700, and Sanctions Screening).

---

## 1. Labels Supported by the Neural Model (FinBERT NER)

The FinBERT NER model (`finbert_ner_new_v4_onnx`) is trained on a 26-class **BILOU** token-tagging schema. During pipeline post-processing (`merge_subwords` and `merge_entities`), all token tags (`B-`, `I-`, `L-`, `U-`) and background `O` tokens are automatically decoded and merged into their **14 canonical base entity labels**:

### Canonical Base Model Labels (14 Entities)

| Base Model Label | BILOU Tags in Model Config | Description | Real-World Telemetry Examples |
| :--- | :--- | :--- | :--- |
| **`GOODS`** | `B-GOODS`, `I-GOODS`, `L-GOODS` | Commercial merchandise, traded items, industrial equipment, chemicals, raw materials, agricultural produce. | `EPOXY RESIN`, `HOT ROLLED STEEL COILS`, `ALCOHOLS SATURATED MONOHYDRIC`, `ROUGH DIAMONDS`, `SOLAR PANELS`, `HYDRAULIC PUMPS` |
| **`ORG`** | `B-ORG`, `I-ORG`, `L-ORG` | Companies, corporate entities, financial institutions, manufacturers, shipping lines, counterparties. | `MERIDIAN MACHINERY GMBH`, `POSCO HOLDINGS INC`, `DELL TECHNOLOGIES INC`, `ABB LTD`, `ROBERT BOSCH GMBH` |
| **`PERSON`** | `B-PERSON`, `L-PERSON` | Individual names, authorized signatories, customers, beneficiaries, ordering parties, remitters. | `Arjun Mehta`, `Rahul Sharma`, `Michael Anderson`, `Maria Fernandez`, `Sofia Martinez` |
| **`ADDRESS`** | `B-ADDRESS`, `I-ADDRESS`, `L-ADDRESS` | Postal addresses, warehouse locations, logistics facilities, ports, delivery points. | `CIF LOS ANGELES`, `DUBAI FREE ZONE BUILDING 4`, `HAMBURG WAREHOUSE DOCK 7`, `PORT SHANGHAI` |
| **`VESSEL`** | `B-VESSEL`, `I-VESSEL`, `L-VESSEL` | Ship and vessel names in maritime trade and transport documentation. | `EVER GIVEN`, `MAERSK ESSEX`, `MSC OSCAR`, `HAI PHONG`, `GOLDEN MERIDIAN` |
| **`AIRCRAFT`** | `B-AIRCRAFT`, `I-AIRCRAFT`, `L-AIRCRAFT` | Aircraft identifiers, tail prefixes, registration codes, flight indicators. | `EP-1234`, `VT-ABC`, `N123AB`, `VAL-600-C`, `A6-XYZ` |
| **`REFERENCE`** | `U-REFERENCE` | General alphanumeric references, transaction reference strings, model/part numbers, contract/invoice references. | `CNC-X5-1200`, `TRD-27-01446`, `DOC/27/1485`, `REF/2027/1337`, `PO/27/1224`, `INV-2026-01000` |
| **`AMOUNT`** | `U-AMOUNT` | Quantitative numeric values, batch quantities, unit counts, monetary numbers. | `1,000 MT`, `8,400 PCS`, `44,152.00`, `120 KG`, `2,666 MT`, `524,973.00` |
| **`ACCOUNT`** | `U-ACCOUNT` | Bank account numbers, customer ledger numbers, virtual account strings. | `987654321012`, `0012948102`, `1234567890` |
| **`DATE`** | `U-DATE` | Calendar dates, value dates, shipment dates, invoice dates. | `24-AUG-2026`, `16-NOV-2026`, `12-DEC-2026`, `13-OCT-2026`, `21-JAN-2026` |
| **`TIME`** | `U-TIME` | Clock times, timestamps, operational time markers. | `14:30:00`, `02:30 PM`, `1430Z` |
| **`EMAIL`** | `U-EMAIL` | Email addresses extracted from free-text narratives. | `operations@meridian.com`, `trade.finance@hdfcbank.com` |
| **`PHONE`** | `U-PHONE` | Phone, mobile, and facsimile numbers. | `+1-555-0199`, `+91 9876543210`, `+44 20 7946 0912` |
| **`SWIFT`** | `U-SWIFT` | SWIFT / BIC codes in message narratives. | `HDFCINBBXXX`, `DEUTDEFFXXX`, `CHASUS33XXX` |

---

## 2. Exact Labels Supported by the Regex Engine (43 Rules)

> **Note on `sub_type` field in API response:**
> When an entity is extracted by the deterministic regex engine, the response object includes an explicit `sub_type` attribute (e.g. `"sub_type": "PAN_INDIA"`, `"sub_type": "IFSC"`, `"sub_type": "IMO_NUMBER"`, `"sub_type": "CIN_INDIA"`). Client applications (such as SAMS-AML) can map this `sub_type` directly to fine-grained domain fields without needing to re-evaluate regular expressions.

### A. Pure Deterministic & Checksum-Validated Labels (Priority: HIGH)

These patterns match standardized international formats and feature algorithmic validation (e.g., Luhn algorithm, ISO 7064 Mod 97-10 check, ISO 6346 container check, Verhoeff algorithm).

| Entity Label | Format Standards & Sub-Types Covered | Validation / Features |
| :--- | :--- | :--- |
| **`BANK_IDENTIFIER`** | • **IBAN**: ISO 13616 International Bank Account Number (15–34 alphanumeric)<br>• **SWIFT/BIC**: ISO 9362 8-char or 11-char Bank Identifier Code<br>• **IFSC**: Reserve Bank of India 11-char code (`[A-Z]{4}0[A-Z0-9]{6}`)<br>• **ABA / Fedwire**: US 9-digit Routing Transit Number<br>• **Sort Code**: UK 6-digit bank code (`XX-XX-XX`)<br>• **BSB**: Australian 6-digit Bank-State-Branch code (`XXX-XXX`)<br>• **CLABE**: Mexican 18-digit Standardized Bank Code<br>• **CNAPS / NCC**: Chinese 12-digit National Clearing Code<br>• **MICR**: US Cheque transit number (`:XXXXXXXXX:`) | • ISO 13616 Mod-97 checksum validation for IBAN<br>• ISO 9362 SWIFT syntax & context gating<br>• RBI IFSC structural validation |
| **`CARD_IDENTIFIER`** | • **16-Digit Cards**: Visa, Mastercard, Discover, UnionPay, RuPay (`4-4-4-4`)<br>• **AMEX**: American Express 15-digit cards (`4-6-5` format starting with `34`/`37`)<br>• **19-Digit Cards**: Maestro, Visa Electron (`4-4-4-4-3`)<br>• **Card BIN**: 6-digit Bank Identification Number / Issuer BIN | • Luhn Algorithm (Mod-10) check on 15, 16, and 19-digit numbers<br>• BIN context keyword gating |
| **`SECURITY_IDENTIFIER`** | • **ISIN**: ISO 6166 International Securities Identification Number (12-char)<br>• **FIGI**: Financial Instrument Global Identifier (`BBG` + 9 alphanumeric)<br>• **CUSIP**: Committee on Uniform Security Identification Procedures (9-char US/CA)<br>• **SEDOL**: Stock Exchange Daily Official List (7-char UK/Ireland)<br>• **Bloomberg Ticker**: Ticker + exchange market code (`AAPL US`, `RELIANCE IN`)<br>• **Reuters RIC**: Reuters Instrument Code (`ticker.exchange_code`) | • ISO 6166 ISIN Luhn Mod-10 check digit verification<br>• SEDOL weighted check digit calculation<br>• Distinct token boundaries preventing IBAN collision |
| **`COMPANY_IDENTIFIER`** | • **LEI**: ISO 17442 Legal Entity Identifier (20-char alphanumeric)<br>• **CIN**: Indian Corporate Identity Number (21-char MCA format `U/L + 5 digits + 2 alpha + 4 digits + 3 alpha + 6 digits`)<br>• **DUNS**: Dun & Bradstreet 9-digit number (`XX-XXX-XXXX` and raw)<br>• **CRN UK**: Companies House 8-digit or 2-letter + 6-digit registration number<br>• **Generic Corporate Registration**: Multi-country corporate reg IDs (5–15 chars)<br>• **Stock Ticker Symbol**: 1–5 uppercase letters (NYSE, NASDAQ, LSE, BSE, NSE) | • ISO 17442 Mod 97-10 check digit validation on LEIs<br>• Context keyword gating for generic CRN and stock ticker symbols |
| **`GOVERNMENT_IDENTIFIER`** | • **India PAN**: Permanent Account Number (`[A-Z]{5}\d{4}[A-Z]`)<br>• **India GSTIN**: 15-char Goods & Services Tax ID (`State + PAN + Entity + Z + Check`)<br>• **India Aadhaar**: 12-digit UIDAI number (with 4-4-4 grouping support)<br>• **India Voter ID**: Election Photo Identity Card (EPIC: `[A-Z]{3}\d{7}`)<br>• **India Driving License**: State code + RTO + year + license number<br>• **US SSN**: Social Security Number (`XXX-XX-XXXX` with invalid prefix exclusions)<br>• **US EIN**: Employer Identification Number (`XX-XXXXXXX`)<br>• **US ITIN**: Individual Taxpayer ID (`9XX-7X/8X-XXXX`)<br>• **UK NI Number**: National Insurance Number (`[A-CEGHJ-PR-TW-Z]{2}\d{6}[ABCD]`)<br>• **Canada SIN**: Social Insurance Number (3-3-3 digit format)<br>• **EU VAT**: 2-letter country code + 2–12 alphanumeric characters<br>• **TIN**: Generic 9–12 digit Taxpayer Identification Number<br>• **Passport**: International passport numbers (1–2 letters + 6–9 digits) | • Verhoeff check / structural state code verification<br>• Context-keyword gating for Passport, Aadhaar, Voter ID, DL, and TIN |
| **`CONTAINER_IDENTIFIER`** | • **ISO 6346 Shipping Container**: 4-letter owner/category code (`U/J/Z`) + 6 serial digits + 1 check digit (e.g. `MSKU1234567`, `CSQU3054383`) | • ISO 6346 algorithmic check digit verification |
| **`VESSEL_IDENTIFIER`** | • **IMO Number**: International Maritime Organization 7-digit ship ID (`IMO 1234567`)<br>• **MMSI**: Maritime Mobile Service Identity (9 digits)<br>• **Vessel Call Sign**: ITU radio call sign (1–2 letters + optional digits + 2–4 letters) | • IMO 7-digit check digit calculation (`IMO + 7 digits`)<br>• Context gating on MMSI and radio call signs |
| **`AIRCRAFT_IDENTIFIER`** | • **Country Tail Numbers**: US (`N...`), India (`VT-XXX`), UK (`G-XXXX`), Germany (`D-XXXX`), France (`F-XXXX`), Australia (`VH-XXX`), Canada (`C-XXXX`)<br>• **Generic Tail Registration**: 2-letter country prefix + 3–4 letters<br>• **Flight Number**: 2-letter IATA airline code + 1–4 digits (`AI123`, `EK204`, `AA5678`)<br>• **ICAO Airport Code**: 4-letter airport code (`VABB`, `KJFK`, `EGLL`)<br>• **IATA Airport Code**: 3-letter airport code (`BOM`, `JFK`, `LHR`, `DXB`, `SIN`) | • Country-specific registration format matching<br>• Context keyword verification on flight numbers and airport codes |
| **`CRYPTO_ADDRESS`** | • **Ethereum / EVM**: 0x + 40 hex characters (ERC-20, BSC, Polygon, Arbitrum)<br>• **Bitcoin Legacy**: Base58Check starting with `1` (P2PKH) or `3` (P2SH) (25–34 chars)<br>• **Bitcoin SegWit / Bech32**: `bc1` + 39–59 lowercase alphanumeric chars<br>• **TRON**: Base58Check starting with `T` (34 characters)<br>• **Solana**: Base58 wallet address (32–44 characters)<br>• **Litecoin**: Base58 starting with `L` or `M`<br>• **Dogecoin**: Base58 starting with `D`<br>• **Bitcoin Cash**: CashAddr format (`bitcoincash:q/p...`) | • Exact character set and length constraints<br>• Evaluated after CRYPTO_TRANSACTION to prevent hash collisions |
| **`CRYPTO_TRANSACTION`** | • **EVM Transaction Hash**: `0x` + 64 hex characters<br>• **Bitcoin TXID**: Raw 64 hex characters (with transaction context)<br>• **Solana Signature**: Base58 transaction signature (87–88 characters) | • Exact length & hexadecimal validation<br>• Context window gating on raw 64-hex strings |
| **`CRYPTO_IDENTIFIER`** | • **Smart Contract Address**: 0x + 40 hex characters with smart contract keywords<br>• **ENS Name**: Ethereum Name Service domains ending in `.eth` | • Contract context gating (token, mint, protocol, contract)<br>• Distinct from general wallet addresses |
| **`HS_CODE`** | • **Dotted HS Code**: 6, 8, or 10-digit Harmonized Tariff codes (`8471.30.00`, `2905.11.00`)<br>• **Raw HS Code**: 6, 8, or 10-digit raw numeric tariff codes with `HS:` / `TARIFF:` context | • WCO Chapter and Heading syntax boundaries<br>• Context-keyword gating for raw numeric codes |
| **`EMAIL`** | • **RFC 5322 Email**: Standard email addresses (`name@domain.tld`) | • Strict token boundary isolation |
| **`PHONE_NUMBER`** | • **E.164 International**: `+` country code + 7–15 digits with spaces/hyphens<br>• **National Formats**: US/Canada `(XXX) XXX-XXXX`, India `+91 XXXXX XXXXX`, UK local | • ITU-T E.164 length limits (8 to 15 digits)<br>• Evaluated late to avoid IP/date conflict |
| **`URL`** | • **Web URLs**: `http://`, `https://`, `ftp://` with domain, path, parameters, ports | • Precedence over standalone DOMAIN tokens |
| **`DOMAIN`** | • **FQDN**: Fully Qualified Domain Names with valid IANA TLDs | • Captures leftover domains not consumed by URL/EMAIL |
| **`IP_ADDRESS`** | • **IPv4**: Standard dotted-decimal notation (`192.168.1.1`)<br>• **IPv6**: Full and compressed 8-group hexadecimal notation (`2001:db8::1`) | • Octet numerical range checks (0–255 for IPv4)<br>• Evaluated after MAC_ADDRESS |
| **`MAC_ADDRESS`** | • **IEEE 802 MAC**: 6 pairs of colon or hyphen separated hex digits (`00:1A:2B:3C:4D:5E`, `00-1A-2B-3C-4D-5E`) | • Evaluated before IPv6 to eliminate delimiter collision |
| **`DEVICE_IDENTIFIER`** | • **IMEI**: 15-digit International Mobile Equipment Identity (with optional `AA-BBBBBB-CCCCCC-D` grouping)<br>• **IMSI**: 14 or 15-digit International Mobile Subscriber Identity<br>• **Advertising ID**: 36-char UUID format (Google GAID, Apple IDFA) | • Luhn check digit validation on IMEIs<br>• Context keyword requirement on IMSI and Ad IDs |
| **`DATETIME`** | • **ISO 8601 / RFC 3339**: Timestamps with `T` separator, seconds, and timezones (`2026-08-22T14:30:00Z`, `2026-08-22 14:30:00+05:30`)<br>• **Slash / Dash Timestamps**: `DD/MM/YYYY HH:MM:SS` | • Evaluated first in registry to consume full timestamps before DATE or TIME fire |
| **`DATE`** | • **Standard Separators**: `DD-MM-YYYY`, `YYYY-MM-DD`, `DD/MM/YYYY`, `DD.MM.YYYY`<br>• **Text Months**: `DD-Mon-YYYY` (`24-AUG-2026`), `Mon DD, YYYY`, `DD Month YYYY`<br>• **SWIFT Compact Date**: `YYMMDD` (with context keywords `VAL`, `EXP`, `DTD`) | • Valid calendar day (1–31), month (1–12), and year ranges<br>• Word boundary protection |
| **`TIME`** | • **12-Hour Format**: `hh:mm:ss AM/PM`, `hh:mm am/pm`<br>• **24-Hour Format**: `HH:MM:SS`, `HH:MM`<br>• **UTC / Military Time**: `HHMMZ`, `HH:MM UTC`, `HH:MM:SS GMT` | • Hour (0–23) and minute (0–59) validation |
| **`MONEY`** | • **Currency Symbol + Amount**: `$1,000.00`, `€500.50`, `£250`, `₹10,00,000.00`, `¥10000`, `AED 44,152.00`<br>• **ISO Code + Amount**: `USD 50,000.00`, `EUR 1,250.00`, `GBP 100`, `INR 5000`, `CNY 524,973.00`<br>• **Spelled-Out Currency**: `500 US Dollars`, `1,000 Euros` | • Combined currency token and numeric amount format validation (handles comma/dot separators) |
| **`PERCENTAGE`** | • **Symbol**: `30%`, `12.5%`, `0.75%`<br>• **Spelled-Out**: `30 percent`, `12.5 per cent`, `10 pct`<br>• **Basis Points**: `25 bps`, `50 basis points` | • Numeric value + percent indicator |
| **`QUANTITY`** | • **Trade Units of Measure**: `1,000 MT`, `500 PCS`, `250 KG`, `50 BALES`, `100 DRUMS`, `22 NOS`, `10 CARTONS`, `5 BOXES`<br>• **Prefixed Quantities**: `QTY: 500`, `QUANTITY 1,000`, `SUPPLY OF 22`, `DELIVERY OF 1,000` | • Comprehensive trade unit dictionary matching (weight, volume, count, packaging) |
| **`GEO_COORDINATE`** | • **Decimal Degrees**: Latitude/Longitude pairs (`12.9716° N, 77.5946° E`, `12.9716, 77.5946`)<br>• **DMS Notation**: Degrees, Minutes, Seconds (`12°58'17.8"N 77°35'40.6"E`) | • Latitude (-90 to 90) and Longitude (-180 to 180) boundary checks |
| **`FILE_IDENTIFIER`** | • **File Hashes**: SHA-256 (64 hex), SHA-1 (40 hex), MD5 (32 hex)<br>• **File Names**: Names with extensions (`.pdf`, `.csv`, `.xlsx`, `.docx`, `.xml`, `.json`, `.zip`, `.tar`, `.gz`, `.png`, `.jpg`, `.jpeg`, `.doc`, `.txt`) | • Context-gated against collision with crypto transaction hashes |
| **`DIGITAL_IDENTIFIER`** | • **Certificate Fingerprint**: X.509 SHA-1 / SHA-256 fingerprint (colon-delimited hex pairs)<br>• **PEM Headers**: `-----BEGIN CERTIFICATE-----`, `-----BEGIN PUBLIC KEY-----` | • Colon-separated 20 or 32 hex byte validation |
| **`NETWORK_IDENTIFIER`** | • **ASN**: Autonomous System Numbers (`AS15169`, `ASN-32934`)<br>• **Port Number**: Network ports (1–65535 with port context)<br>• **Network Session**: Session IDs, Connection tokens<br>• **User Agent**: Browser and client User-Agent strings | • Port range (1 to 65535) and keyword gating |

---

### B. Telemetry & Context-Gated Institutional Identifiers (Priority: HIGH / MEDIUM)

These labels support real-world SWIFT MT700 trade finance fields and ISO 20022 remittance messages (`RmtInf/Ustrd`), with context-window verification, trade reference separators (`-`, `/`, `+`), and ISO slash-tag syntax (`/INV/`, `/PO/`, `/ROC/`, `/CTR/`, `/LC/`, `/BL/`, `/AWB/`).

| Entity Label | Supported Identifier Formats & Sub-Types Covered | Context Gating & Syntax Details |
| :--- | :--- | :--- |
| **`DOCUMENT_IDENTIFIER`** | • **ISO Slash-Tags**: `/INV/INV-100`, `/PO/PO-200`, `/ROC/123`, `/CTR/456`, `/CN/789`, `/DN/012`, `/LC/HDFC123`, `/BL/MAEU123`, `/AWB/123-45678901`<br>• **Invoices**: Commercial Invoices (`INV-2026-01000`, `INVOICE-2026/1113`, `INV#01074`, `PI-31003`)<br>• **Purchase Orders**: `PO-12345`, `PO#PO#01187`, `PO/27/1224`, `P.O. 98765`<br>• **Letters of Credit**: `LC-2026/01374`, `LC/HDFC/2026`, `L/C NO: 123456`, `DOCUMENTARY CREDIT NO. 789`<br>• **Transport Documents**: Ocean B/L (`BL-99201`, `B/L 98765`, `MAEU123456789`), Air Waybills (`AWB-123-45678901`)<br>• **Trade References**: MT700 contract references (`VGSM-25/005`, `CGSM-25/002`, `Q+50228388`, `REF+12345`, `REF/2027/1337`, `TRD-27-01446`)<br>• **Bills & Receipts**: `BILL-1234`, `RECEIPT-9988`, `REC#1002`, `BILL OF ENTRY NO. 8872`<br>• **Cheques**: `CHQ-123456`, `CHEQUE NO 789012`<br>• **Generic Alphanumeric Document IDs**: Context-gated document strings | • Highest priority matching on standard ISO 20022 slash-tags<br>• Delimiter-strict prefix matching (no optional space before delimiter)<br>• Hyphen-aware boundaries |
| **`PAYMENT_IDENTIFIER`** | • **SWIFT UETR**: Unique End-to-End Transaction Reference (RFC 4122 UUID v4: `8-4-4-4-12` hex chars)<br>• **UUID Payment Tracking**: Generic UUID v1/v4 payment IDs<br>• **UTR**: Unique Transaction Reference (India RTGS/NEFT: 16 or 22 alphanumeric chars e.g. `HDFCR52024010100000001`)<br>• **Authorization Code**: Credit/Debit auth codes (`AUTH-123456`, `APPROVAL CODE 7890`)<br>• **ISO 20022 Payment Fields**: `EndToEndId`, `InstructionId` (`InstrId`), `TxId`, `ClrSysRef`, `MsgId`<br>• **Trace / Confirmation Numbers**: `TRACE#123456`, `CONFIRMATION NO: 998877` | • Strict RFC 4122 UUID regex<br>• Banking UTR length and bank-prefix validation<br>• ISO 20022 XML tag and narrative matching |
| **`ACCOUNT_IDENTIFIER`** | • **Prefixed Account Numbers**: `ACCT-123456789`, `ACCOUNT# 987654321`, `A/C NO 0012948102`<br>• **Virtual Account Numbers (VAN)**: `VAN-123456789`, `VIRTUAL ACCT 887766`<br>• **Customer IDs / CIF**: `CIF-12345678`, `CUSTOMER ID: 998877`, `CLIENT NO CL-99201`<br>• **Wallet IDs**: `WALLET ID: 123456`, `PAYTM/UPI WALLET`<br>• **Account Alias / IBAN Alias**: Alphanumeric customer account aliases | • Context-keyword window gating (30 chars)<br>• Pure digits vs alphanumeric account structures |
| **`CONTRACT_IDENTIFIER`** | • **Prefixed Contracts**: `CT-2026-6155`, `CONTRACT-1296/26`, `CONT/2024/001`<br>• **Agreement Identifiers**: Master Service Agreements (`MSA-2026-99`), Policy Agreement IDs (`AGREEMENT-123`, `SLA#8872`)<br>• **Generic Alphanumeric Contract Numbers**: With contract context | • Delimiter support for `-`, `/`, and `_`<br>• Context gating for generic contract tokens |
| **`LOAN_IDENTIFIER`** | • **Prefixed Loans**: `LN-2024-001234`, `LOAN-ABC-123`<br>• **Mortgage Numbers**: `MTG-998877`, `MORTGAGE NO 12345678901`<br>• **Credit Facility Numbers**: `FACILITY ID CF-99201` | • Institution-specific loan reference patterns with context keywords |
| **`INSURANCE_IDENTIFIER`** | • **Policy Numbers**: `POL-2024-001234`, `POLICY NO 987654321`, `INS-ABC-123`<br>• **Claim Numbers**: `CLM-2024-001234`, `CLAIM ID 123456789`<br>• **Cover Notes**: `COVER NOTE CN-8872` | • Context-gated policy and claim identification |
| **`MERCHANT_IDENTIFIER`** | • **MCC**: 4-digit Merchant Category Code (`5411`, `5812`, `6011`)<br>• **Acquirer MID**: 15-digit Acquirer Merchant ID (`123456789012345`)<br>• **Merchant ID (MID)**: `MID-12345678`, `MERCHANT ID: 998877`<br>• **Merchant Terminal ID**: `TID-12345678`, `POS MID 554433` | • 4-digit MCC context validation<br>• MID length and prefix verification |
| **`TERMINAL_IDENTIFIER`** | • **ATM IDs**: `ATM-1234`, `ATM ID 9988`, `ATM/MUM/001`<br>• **POS Terminals**: `POS-1234`, `TERM1234`, `TERMINAL ID 776655`, `POS TERMINAL LONG-TERM-1234`<br>• **Kiosks & Hardware**: Kiosk Terminal IDs, Terminal Serial Numbers | • ATM and POS keyword gating |
| **`BRANCH_IDENTIFIER`** | • **Prefixed Branch Codes**: `BR-1234`, `BRANCH-001`, `BRANCH ID BR102`<br>• **Numeric Branch Codes**: 3–6 digit branch codes with context<br>• **Transit Codes**: Alphanumeric branch transit numbers | • Context-window gating prevents false numeric matches |
| **`EMPLOYEE_IDENTIFIER`** | • **Prefixed Staff IDs**: `EMP-1234`, `STAFF-9988`, `EMPLOYEE ID 5544`<br>• **Staff Numbers**: 4–8 digit numeric staff identifiers<br>• **Internal User IDs**: `USER_123`, `OPERATOR ID OP99`, `MAKER USER ID` | • Gated with employee/staff/user context keywords |
| **`AUDIT_IDENTIFIER`** | • **Maker IDs**: `MAKER ID: john.doe_1`, `PREPARED BY USER123`<br>• **Checker IDs**: `CHECKER ID: admin_02`, `VERIFIED BY CHECKER1`<br>• **Approval IDs**: `APPROVAL ID 123456`, `AUD-1234`, `AUDIT REF 9988` | • Context gating on audit, maker, checker, approver keywords |
| **`WORKFLOW_IDENTIFIER`** | • **Workflow UUID**: Standard 36-char UUID workflow run IDs<br>• **Batch IDs**: `BATCH-1234`, `WF-1234`, `BATCH NO 998877`<br>• **Job & Queue IDs**: `JOB ID 123456`, `QUEUE ID Q-9988`, `PROCESS ID 5544` | • Gated with batch, job, queue, workflow keywords |
| **`LEGAL_IDENTIFIER`** | • **Court Case Numbers**: `WP(C) 1234/2024`, `SUIT NO 55/2023`, `CIVIL APPEAL 99/2022`<br>• **Police FIR Numbers**: `FIR NO 123/2024`, `123/2024`<br>• **Legal Notices & Warrants**: `LEGAL-123`, `WARRANT NO 9988`, `REGULATORY DOCKET ID` | • Court case and law enforcement notice pattern matching |
| **`VEHICLE_IDENTIFIER`** | • **India Registration**: `MH12AB1234`, `DL8CAB1234`, `KA05MN9999` (State code + RTO + Series + 4 digits)<br>• **UK Registration**: Current format `AB12 ABC` (2 letters + 2 digits + 3 letters) and old format `ABC 1234D`<br>• **Germany Registration**: `M-AB1234`, `B-XY999` (City code + letters + digits + optional `E`)<br>• **US License Plates**: 1–7 alphanumeric characters with state plate context<br>• **UIC Railway Wagon**: 12-digit international format (`31-80-0000000-0`) with type & country codes<br>• **Generic Railway Wagon**: 6–10 digit wagon numbers with wagon context<br>• **Generic Vehicle Plate**: Multi-country alphanumeric vehicle registration numbers | • Country-specific license plate structure matching<br>• UIC 12-digit railway freight format<br>• Context keyword verification for generic plates |

---

## 3. Conflict Resolution & Precedence Matrix

When candidate spans overlap between the Neural Model and the Regex Engine, `predict.py` executes `resolve_span_conflicts()` with the following priority hierarchy:

```mermaid
graph TD
    A["Input Text"] --> B["FinBERT NER (ONNX)"]
    A --> C["Regex Engine (43 Rules)"]
    B --> D["Raw ML Candidates (Priority Rank: 2)"]
    C --> E["Checksum / Specific Regex (Priority Rank: 3 - HIGH)"]
    C --> F["Context Regex (Priority Rank: 2 - MEDIUM)"]
    C --> G["Fallback Patterns (Priority Rank: 1 - LOW)"]
    D --> H["resolve_span_conflicts()"]
    E --> H
    F --> H
    G --> H
    H --> I["Post-Processed Cleaned Entities"]
```

1. **`Priority.HIGH` (Rank 3)**: Checksum-verified identifiers (IBAN, Card numbers, ISIN, Container IDs, LEI) and ISO slash-tag syntax (`/INV/`, `/PO/`, `/ROC/`, `/CTR/`, `/LC/`). Always supersedes ML model predictions.
2. **`Priority.MEDIUM` (Rank 2)**: Context-gated regex rules and **FinBERT ML model predictions**. Tie-broken by span length and model confidence score.
3. **`Priority.LOW` (Rank 1)**: Generic fallback alphanumeric patterns. Yields to ML predictions and higher-priority regex rules.
