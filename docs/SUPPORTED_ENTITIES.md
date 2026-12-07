# Supported Entities & Identifiers

This document provides the definitive reference of all entities, identifiers, and telemetry formats extracted by the FinBERT engine, categorized by the specific engine that extracts them.

The system partitions extraction across three specialized engines:
1. **Neural Sequence Model (DeBERTa-v3)**: Extracts 7 contextual, free-text entity categories using deep learning.
2. **Rule-Based Regex Engine (43 Labels / 186 Rules)**: Extracts 43 structured, format-bound institutional labels using regex patterns, programmatic checksum validators, and context keywords.
3. **Rust Country Lookup Engine (Aho-Corasick)**: Extracts geographic entities (`COUNTRY`), ISO codes, demonyms, and multilingual names.

---

## 1. Entities Supported by the Neural Sequence Model (DeBERTa-v3)

The deep learning model (`deberta_v3_small_ner_v2_onnx`) is fine-tuned with a **BIO** token classification head to recognize **7 core unstructured entities** where sentence context, syntax, and natural language understanding are required:

| Model Entity | Description | Real-World Telemetry Examples |
| :--- | :--- | :--- |
| **`PERSON`** | Individual names, authorized signatories, remitter names, beneficiary names, ordering parties. | `Arjun Mehta`, `Rahul Sharma`, `Michael Anderson`, `Maria Fernandez`, `A Rahman Mohamad Iqbal` |
| **`ORG`** | Corporate entities, companies, financial institutions, manufacturers, shipping lines, counterparties. | `Meridian Machinery GmbH`, `POSCO Holdings Inc`, `ABB Ltd`, `HDFC Bank`, `Robert Bosch GmbH` |
| **`GOODS`** | Commercial merchandise, traded commodities, industrial equipment, chemicals, raw materials, agricultural produce. | `Rough Diamonds`, `Hot Rolled Steel Coils`, `Epoxy Resin`, `Hydraulic Pumps`, `Aluminum powder`, `Zirconium powder` |
| **`VESSEL`** | Maritime ship names, vessel indicators in bills of lading and maritime transport narratives. | `Ever Given`, `Maersk Essex`, `MSC Oscar`, `Hai Phong`, `Golden Meridian` |
| **`AIRCRAFT`** | Commercial cargo planes, aircraft models, flight indicators in air waybills. | `Boeing 777F`, `Airbus A330-200F`, `EP-1234`, `VT-ABC` |
| **`ADDRESS`** | Postal addresses, warehouse locations, logistics facilities, ports of loading and discharge. | `CIF Port Mundra`, `Dubai Free Zone Building 4`, `Hamburg Warehouse Dock 7`, `Port Shanghai`, `Emerson No. 148 Piso 7` |
| **`REFERENCE`** | Alphanumeric transaction reference strings, model/part numbers, unstructured contract or invoice codes in narratives. | `CNC-X5-1200`, `TRD-27-01446`, `DOC/27/1485`, `REF/2027/1337` |

---

## 2. Entities Supported by the Rule-Based Regex Engine

The deterministic regex engine comprises **43 modular label definitions** and **186 compiled rules** designed for zero false-positives.

### A. Pure Deterministic & Checksum-Validated Labels (Priority: HIGH)

These patterns match standardized international formats and feature algorithmic validation (e.g. Luhn algorithm, ISO 7064 Mod 97-10 check, ISO 6346 container check).

| Regex Entity Label | Supported Formats & Sub-Types | Validation & Features | Example Matches |
| :--- | :--- | :--- | :--- |
| **`BANK_IDENTIFIER`** | • **IBAN**: ISO 13616 International Bank Account Number<br>• **SWIFT/BIC**: ISO 9362 8 or 11-char bank codes<br>• **IFSC**: Reserve Bank of India 11-char bank codes<br>• **ABA / Fedwire**: US 9-digit Routing Transit Number<br>• **Sort Code**: UK 6-digit bank routing code (`XX-XX-XX`)<br>• **BSB**: Australian 6-digit Bank-State-Branch code<br>• **CLABE**: Mexican 18-digit bank code<br>• **CNAPS**: Chinese 12-digit clearing code | ISO 13616 Mod-97 checksum validation on IBANs; RBI structural check on IFSC. | `DE89370400440532013000`, `HDFCINBBXXX`, `HDFC0001234`, `021000021`, `40-00-00`, `123-456` |
| **`CARD_IDENTIFIER`** | • 16-Digit Cards (Visa, Mastercard, RuPay)<br>• 15-Digit AMEX Cards<br>• 19-Digit Cards (Maestro)<br>• 6-digit Card BINs | Algorithmic **Luhn (Mod-10)** check on card numbers; BIN context gating. | `4532-1234-5678-9010`, `3782-822463-10005`, `BIN 401288` |
| **`SECURITY_IDENTIFIER`** | • **ISIN**: ISO 6166 12-character securities code<br>• **CUSIP**: 9-char US/Canada securities identifier<br>• **SEDOL**: 7-char UK/Ireland stock exchange code<br>• **FIGI**: Bloomberg Financial Instrument Global ID<br>• **Stock Tickers**: Bloomberg & Reuters RIC codes | ISO 6166 Luhn Mod-10 check on ISINs; weighted checksum on SEDOLs. | `US0378331005`, `037833100`, `0263494`, `BBG000BLNNH6`, `AAPL.OQ` |
| **`COMPANY_IDENTIFIER`** | • **LEI**: ISO 17442 Legal Entity Identifier (20 chars)<br>• **CIN**: Indian Corporate Identity Number (21 chars)<br>• **DUNS**: Dun & Bradstreet 9-digit number<br>• **CRN**: UK Companies House registration number | ISO 17442 Mod 97-10 check on LEIs; MCA format validation on CINs. | `5493001KJTIIGC8Y1R12`, `U72939MH2008PLC837111`, `12-345-6789`, `01234567` |
| **`GOVERNMENT_IDENTIFIER`** | • **India**: PAN (`ABCDE1234F`), GSTIN (15-char), Aadhaar, Voter ID, Driving License<br>• **United States**: SSN, EIN (`XX-XXXXXXX`), ITIN<br>• **United Kingdom**: National Insurance (NI) Number<br>• **International**: Passport Numbers, EU VAT, Canada SIN | Verhoeff check, structural format matching, and context keywords. | `ABCDE1234F`, `27AAPFU0939L1ZV`, `123-45-6789`, `12-3456789`, `QQ123456A`, `Passport A12345678` |
| **`CONTAINER_IDENTIFIER`** | • ISO 6346 Intermodal Shipping Containers (`4 letters + 6 digits + 1 check digit`) | ISO 6346 check digit calculation. | `MSKU1234567`, `CSQU3054383` |
| **`VESSEL_IDENTIFIER`** | • **IMO Number**: 7-digit ship ID (`IMO + 7 digits`)<br>• **MMSI**: 9-digit Maritime Mobile Service Identity<br>• **Call Sign**: Maritime radio call signs | IMO 7-digit check digit validation. | `IMO 9234567`, `IMO 7394747`, `MMSI 211234560` |
| **`AIRCRAFT_IDENTIFIER`** | • Aviation Tail Numbers (US `N...`, India `VT-...`, UK `G-...`, France `F-...`)<br>• Commercial Flight Numbers (`IATA airline + 1-4 digits`)<br>• IATA/ICAO Airport Codes | Country prefix matching; airline and airport context keywords. | `VT-ABC`, `N12345`, `G-ABCD`, `AI101`, `EK204`, `JFK`, `LHR`, `BOM` |
| **`DEVICE_IDENTIFIER`** | • **IMEI**: 15-digit International Mobile Equipment ID<br>• **IMSI**: 14/15-digit Subscriber Identity<br>• **Ad IDs**: Mobile Advertising UUIDs | Luhn check digit validation on IMEIs; context gating on IMSI. | `IMEI 352099001761482`, `IMSI 310260000000000` |
| **`CRYPTO_ADDRESS`** | • Ethereum / EVM (0x + 40 hex chars)<br>• Bitcoin (Legacy Base58 starting with `1`/`3`, SegWit `bc1`)<br>• Solana, TRON (`T...`), Litecoin | Strict Base58Check and hex format validation. | `0x71C...439`, `1BvBM...vH`, `bc1q...x2`, `TLyqz...5G` |
| **`CRYPTO_TRANSACTION`** | • EVM 64-hex transaction hashes (`0x...`)<br>• Bitcoin 64-hex TXIDs<br>• Solana 88-char signatures | Length and hex boundary verification. | `0x4a5...69f`, `5a1...8f9` |
| **`CRYPTO_IDENTIFIER`** | • Smart contract addresses (0x + 40 hex with contract keywords)<br>• ENS Domains (`.eth`) | Smart contract context gating. | `contract 0x123...abc`, `treasury.eth` |
| **`HS_CODE`** | • Harmonized Commodity Description and Coding System (6, 8, or 10-digit tariff codes) | Dotted notation and tariff context gating. | `8471.30.00`, `2905.11.00`, `HS Code 847130` |
| **`IP_ADDRESS`** | • IPv4 (dotted-decimal) and IPv6 (hexadecimal groups) | Numerical range checks (0–255 per octet for IPv4). | `192.168.1.1`, `10.0.0.254`, `2001:db8::1` |
| **`MAC_ADDRESS`** | • IEEE 802 48-bit MAC addresses | Colon or hyphen-delimited 6 hex pairs. | `00:1A:2B:3C:4D:5E`, `00-50-56-C0-00-08` |
| **`GEO_COORDINATE`** | • Decimal degrees and DMS coordinates | Lat/Long geographic boundary checks. | `12.9716° N, 77.5946° E`, `12°58'17.8"N 77°35'40.6"E` |
| **`DATETIME`** | • Full ISO 8601 timestamps and RFC 3339 timestamps | Evaluated first to consume complete date-time strings. | `2026-08-22T14:30:00Z`, `2026-08-22 14:30:00+05:30` |
| **`DATE`** | • Standard dates (`DD-MM-YYYY`, `YYYY-MM-DD`, `DD/MM/YYYY`)<br>• Text dates (`24-AUG-2026`, `August 24, 2026`)<br>• SWIFT compact dates (`YYMMDD` with `VAL`/`EXP` context) | Valid day (1–31), month (1–12), and year bounds. | `24-AUG-2026`, `2026-11-28`, `15/09/2026`, `VAL 260824` |
| **`TIME`** | • 12-hour (`02:30 PM`), 24-hour (`14:30:00`), UTC/Military (`1430Z`) | Hour (0–23) and minute (0–59) validation. | `14:30:00`, `02:30 PM`, `1430Z`, `09:15 UTC` |
| **`MONEY`** | • Currency symbol + Amount<br>• ISO 4217 Currency Code + Amount<br>• Spelled-out currency amounts | Handles comma/decimal grouping without splitting. | `USD 50,000.00`, `EUR 1,250.00`, `$10,000`, `₹5,00,000.00`, `1,000 US Dollars` |
| **`QUANTITY`** | • Shipping and trade quantities with trade units (weight, volume, count, packaging) | Comprehensive trade unit dictionary. | `1,000 MT`, `500 PCS`, `250 KG`, `50 Bales`, `100 Drums`, `22 Nos`, `10 Cartons` |
| **`PERCENTAGE`** | • Numerical percentages and basis points | Percent symbols, spelled out, and bps. | `12.5%`, `30 percent`, `25 bps`, `50 basis points` |
| **`FILE_IDENTIFIER`** | • Cryptographic file hashes (SHA-256, SHA-1, MD5)<br>• File names with known business/banking extensions | Delimited and gated against crypto hash collision. | `contract_final.pdf`, `remittance.csv`, `export.xlsx` |
| **`DIGITAL_IDENTIFIER`** | • X.509 Certificate fingerprints<br>• PEM Certificate and Public Key headers | Colon-separated hex byte sequences. | `SHA1: 2B:3C:4D:...`, `-----BEGIN CERTIFICATE-----` |
| **`NETWORK_IDENTIFIER`** | • Autonomous System Numbers (ASN)<br>• Network ports and connection session tokens | Port range (1–65535) and keyword gating. | `AS15169`, `ASN-32934`, `PORT 8080` |
| **`URL`** | • Web links and protocol URLs | Protocol and domain boundary matching. | `https://trade.bank.com/secure`, `ftp://files.org` |
| **`DOMAIN`** | • Fully Qualified Domain Names | Valid IANA TLD matching. | `bank.com`, `logistics-hub.net` |
| **`EMAIL`** | • RFC 5322 standard email addresses | Strict token boundary isolation. | `compliance@bank.com`, `trade@company.org` |
| **`PHONE_NUMBER`** | • International E.164 and national phone numbers | Digit length bounds (8–15 digits) and prefix delimiters. | `+1-555-0199`, `+91 9876543210`, `(800) 555-0199` |

---

### B. Institutional Telemetry & Context-Gated Labels (Priority: HIGH / MEDIUM)

These labels support SWIFT MT700 trade finance fields and ISO 20022 remittance messages (`RmtInf/Ustrd`):

| Regex Entity Label | Formats & Sub-Types Covered | Context & Syntax Features | Example Matches |
| :--- | :--- | :--- | :--- |
| **`DOCUMENT_IDENTIFIER`** | • **ISO 20022 Slash-Tags**: `/INV/`, `/PO/`, `/ROC/`, `/CTR/`, `/CN/`, `/DN/`, `/LC/`, `/BL/`, `/AWB/`<br>• **Commercial Invoices**: `INV-`, `INVOICE-`, `INV#`, `PI-` (proforma)<br>• **Purchase Orders**: `PO-`, `PO#`, `PO/`, `P.O.`<br>• **Letters of Credit**: `LC-`, `LC/`, `L/C NO:`, `DOCUMENTARY CREDIT NO.`<br>• **Trade References**: MT700 contract references with hyphens, slashes, or plus signs<br>• **Transport Documents**: Ocean Bills of Lading, Air Waybills<br>• **Bills & Cheques**: `BILL-`, `RECEIPT-`, `CHQ-`, `CHEQUE NO` | Strict prefix delimiters (no optional spaces); supports uppercase MT700 and TitleCase. | `/INV/INV-2026-9900`, `/PO/887766`, `INV-2026-01000`, `PI-31003`, `PO-12345`, `LC/HDFC/2026`, `VGSM-25/005`, `CGSM-25/002`, `REF+12345`, `BL-99201`, `AWB-123-45678901` |
| **`PAYMENT_IDENTIFIER`** | • **SWIFT UETR**: Unique End-to-End Transaction Reference (RFC 4122 UUID v4)<br>• **UTR**: Unique Transaction Reference (India RTGS/NEFT: 16/22 alphanumeric chars)<br>• **ISO 20022 Payment IDs**: `EndToEndId`, `InstructionId`, `TxId`, `ClrSysRef`, `MsgId`<br>• **Authorization & Trace Codes**: Card auth codes, wire confirmation numbers | RFC 4122 UUID syntax; banking UTR length and bank-prefix rules. | `f81d4fae-7dec-11d0-a765-00a0c91e6bf6`, `HDFCR52024010100000001`, `AUTH-123456`, `TRACE#998877` |
| **`ACCOUNT_IDENTIFIER`** | • Prefixed Account Numbers (`ACCT-`, `ACCOUNT#`, `A/C NO`)<br>• Virtual Account Numbers (`VAN-`, `VIRTUAL ACCT`)<br>• Customer CIF Numbers (`CIF-`, `CUSTOMER ID`)<br>• Digital Wallet IDs | 30-character context window gating requiring banking keywords. | `ACCT-123456789`, `A/C NO 0012948102`, `VAN-998877`, `CIF-12345678` |
| **`CONTRACT_IDENTIFIER`** | • Master Service Agreements (`MSA-`)<br>• Trade Contracts (`CT-`, `CONTRACT-`, `CONT/`)<br>• Service Level Agreements (`SLA#`) | Delimiter support for `-`, `/`, and `_` with contract keywords. | `CT-2026-6155`, `CONTRACT-1296/26`, `MSA-2026-99` |
| **`LOAN_IDENTIFIER`** | • Loan Numbers (`LN-`, `LOAN-`)<br>• Mortgage Numbers (`MTG-`, `MORTGAGE NO`)<br>• Credit Facility IDs (`FACILITY ID CF-`) | Gated by loan, mortgage, and lending context keywords. | `LN-2024-001234`, `LOAN-ABC-123`, `MTG-998877` |
| **`INSURANCE_IDENTIFIER`**| • Policy Numbers (`POL-`, `POLICY NO`)<br>• Insurance Claim IDs (`CLM-`, `CLAIM ID`)<br>• Marine/Cargo Cover Notes (`COVER NOTE CN-`) | Gated by policy, claim, and insurance context keywords. | `POL-2024-001234`, `CLM-998877`, `COVER NOTE CN-8872` |
| **`MERCHANT_IDENTIFIER`** | • **MCC**: 4-digit Merchant Category Codes (`5411`, `5812`, `6011`)<br>• **Merchant IDs**: `MID-`, `MERCHANT ID`<br>• **Acquirer MIDs**: 15-digit banking acquirer merchant identifiers | 4-digit numerical range check with merchant context keywords. | `MCC 5411`, `MID-12345678`, `MERCHANT ID 998877` |
| **`TERMINAL_IDENTIFIER`** | • ATM IDs (`ATM-`, `ATM ID`, `ATM/MUM/`)<br>• POS Terminal IDs (`POS-`, `TERM-`, `TID-`) | ATM and POS keyword requirements. | `ATM-1234`, `ATM ID 9988`, `POS-1234`, `TID-99201` |
| **`BRANCH_IDENTIFIER`**   | • Branch Codes (`BR-`, `BRANCH-`, `BRANCH ID`)<br>• Numeric Branch Transit Numbers | Branch context gating prevents plain number collisions. | `BR-1234`, `BRANCH-001`, `BRANCH ID BR102` |
| **`EMPLOYEE_IDENTIFIER`** | • Staff Numbers (`EMP-`, `STAFF-`, `EMPLOYEE ID`)<br>• Bank Maker / Operator IDs (`USER_`, `OPERATOR ID`) | Employee and internal user keyword gating. | `EMP-1234`, `STAFF-9988`, `OPERATOR ID OP99` |
| **`AUDIT_IDENTIFIER`**    | • Banking Maker IDs (`MAKER ID:`)<br>• Checker IDs (`CHECKER ID:`)<br>• Supervisory Approval IDs (`APPROVAL ID`) | Audit, verification, and maker-checker keyword gating. | `MAKER ID: john.doe_1`, `CHECKER ID: admin_02`, `APPROVAL ID 123456` |
| **`WORKFLOW_IDENTIFIER`** | • Batch Numbers (`BATCH-`, `BATCH NO`)<br>• Queue IDs (`QUEUE ID Q-`, `WF-`)<br>• Job / Process IDs (`JOB ID`, `PROCESS ID`) | Operational queue and batch keyword gating. | `BATCH-1234`, `WF-1234`, `QUEUE ID Q-9988` |
| **`LEGAL_IDENTIFIER`**    | • Court Case Numbers (`WP(C) 1234/2024`, `SUIT NO`)<br>• Police FIR Numbers (`FIR NO 123/2024`)<br>• Regulatory Warrants and Legal Notices | Legal proceeding and court jurisdiction pattern matching. | `WP(C) 1234/2024`, `SUIT NO 55/2023`, `FIR NO 123/2024` |
| **`VEHICLE_IDENTIFIER`**  | • License Plates: India (`MH12AB1234`), UK (`AB12 ABC`), Germany (`M-AB1234`), US<br>• Freight Wagons: International UIC 12-digit railway wagons (`31-80-0000000-0`) | Country-specific registration format rules and UIC wagon syntax. | `MH12AB1234`, `DL8CAB1234`, `AB12 ABC`, `M-AB1234`, `31-80-0000000-0` |

---

## 3. Entities Supported by the Rust Country Lookup Engine

Geographic names and country codes are processed exclusively by a compiled **Rust Aho-Corasick automaton** (`libfinbert_lookup.so`). It yields the entity label **`COUNTRY`** with detailed metadata attributes:

| Category | Description | Examples Recognized |
| :--- | :--- | :--- |
| **Sovereign Countries & Territories** | Full canonical English names for 250+ nations recognized by the UN and ISO 3166. | `Germany`, `Singapore`, `United States`, `Japan`, `India`, `United Arab Emirates`, `South Korea` |
| **ISO 3166-1 Alpha-2 Codes** | Official 2-letter country codes (context-verified to prevent two-letter word collision). | `DE`, `SG`, `US`, `JP`, `IN`, `AE`, `GB`, `FR` |
| **ISO 3166-1 Alpha-3 Codes** | Official 3-letter country codes used in international trade and passport zones. | `DEU`, `SGP`, `USA`, `JPN`, `IND`, `ARE`, `GBR`, `FRA` |
| **Demonyms & Nationalities** | Nationality adjectives referring to parties or goods origin. | `German`, `Singaporean`, `American`, `Japanese`, `Indian`, `Emirati`, `British`, `French` |
| **Multilingual Native Names & Translations** | Official native-language country names and common diplomatic translations. | `Deutschland` (Germany), `États-Unis` (United States), `Nippon` (Japan), `Bharat` (India) |
| **Historical & Sanctions Jurisdictions** | Former nations, historical trade accords, and sanctioned regional entities. | `USSR`, `North Korea`, `Syria`, `Crimea`, `Burma` |
| **Word-Boundary Protection** | Built-in boundary checks to ensure short country tokens never trigger false matches inside longer English words. | • `Oman` will **NOT** match inside `Woman`<br>• `Iran` will **NOT** match inside `Tiran` or `Mirand`<br>• `Chad` will **NOT** match inside `Chandelier` |

---

## 4. Canonical Output Schema & Mapping

Once extraction completes, the **Conflict Resolution Engine** resolves overlaps, and the **Label Mapper** (`labels/mapper.py`) harmonizes all entities into the **17 canonical categories**:

| Source Engine | Source Entity Label | Output Canonical Label | Sub-Type Preserved? |
| :--- | :--- | :--- | :--- |
| **Neural Model** | `PERSON` | **`NAME`** | No |
| **Neural Model** | `ORG` | **`ORG`** | No |
| **Neural Model** | `GOODS` | **`GOODS`** | No |
| **Neural Model** | `VESSEL` | **`VESSEL`** | No |
| **Neural Model** | `AIRCRAFT` | **`AIRCRAFT`** | No |
| **Neural Model / Regex** | `ADDRESS`, `GEO_COORDINATE` | **`ADDRESS`** | Optional |
| **Rust Engine** | `COUNTRY` | **`COUNTRY`** | Yes (`COUNTRY`) |
| **Neural Model** | `REFERENCE` | **`ID`** | Optional |
| **Regex Engine** | `BANK_IDENTIFIER` | **`ID`** | Yes (e.g. `IBAN`, `SWIFT_BIC`, `IFSC`) |
| **Regex Engine** | `CARD_IDENTIFIER` | **`ID`** | Yes (e.g. `CREDIT_CARD`, `CARD_BIN`) |
| **Regex Engine** | `SECURITY_IDENTIFIER` | **`ID`** | Yes (e.g. `ISIN`, `CUSIP`, `SEDOL`) |
| **Regex Engine** | `COMPANY_IDENTIFIER` | **`ID`** | Yes (e.g. `LEI`, `CIN_INDIA`, `DUNS`) |
| **Regex Engine** | `GOVERNMENT_IDENTIFIER` | **`ID`** | Yes (e.g. `PAN_INDIA`, `GSTIN`, `US_SSN`, `PASSPORT`) |
| **Regex Engine** | `DOCUMENT_IDENTIFIER` | **`ID`** | Yes (e.g. `COMMERCIAL_INVOICE`, `PURCHASE_ORDER`, `LETTER_OF_CREDIT`, `TRADE_REFERENCE`) |
| **Regex Engine** | `PAYMENT_IDENTIFIER` | **`ID`** | Yes (e.g. `SWIFT_UETR`, `PAYMENT_UTR`) |
| **Regex Engine** | `ACCOUNT_IDENTIFIER` | **`ID`** | Yes (e.g. `ACCOUNT_NUMBER`, `VAN`) |
| **Regex Engine** | Other Identifiers (`CONTAINER`, `VESSEL_ID`, `AIRCRAFT_ID`, `VEHICLE_ID`, `DEVICE_ID`, `HS_CODE`, `CRYPTO`, `CONTRACT`, `LOAN`, `INSURANCE`, etc.) | **`ID`** | Yes (specific format sub-type) |
| **Regex Engine** | `MONEY` | **`AMOUNT`** | Optional |
| **Regex Engine** | `QUANTITY` | **`QUANTITY`** | Optional |
| **Regex Engine** | `PERCENTAGE` | **`PERCENTAGE`** | Optional |
| **Regex Engine** | `DATE`, `DATETIME` | **`DATE`** | Optional |
| **Regex Engine** | `TIME` | **`TIME`** | Optional |
| **Regex Engine** | `PHONE_NUMBER` | **`PHONE`** | Optional |
| **Regex Engine** | `EMAIL` | **`EMAIL`** | Optional |
| **Regex Engine** | `URL` | **`URL`** | Optional |
| **Regex Engine** | `DOMAIN` | **`DOMAIN`** | Optional |
| **Regex Engine** | `IP_ADDRESS` | **`IP_ADDRESS`** | Optional |
| **Regex Engine** | `MAC_ADDRESS` | **`MAC_ADDRESS`** | Optional |
