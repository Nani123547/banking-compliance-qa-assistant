# Public reference library and redistribution terms
Terms checked during development on November 25, 2026. The corpus is intentionally a frozen reference set; it is not automatically updated law.

## 1. Bank customer identification
- Source: US Treasury / FinCEN, **31 CFR § 1020.220, Customer identification program requirements for banks**.
- Edition: **July 1, 2024**, US Code of Federal Regulations.
- Download: https://www.govinfo.gov/content/pkg/CFR-2024-title31-vol3/pdf/CFR-2024-title31-vol3-sec1020-220.pdf
- Terms: https://www.govinfo.gov/about/policies — Public Domain & Copyright Notice; 17 USC §105.
- This is government-authored regulatory text, not a licensed commercial standard. We extract only the requested section, excluding preceding and following regulations where shared PDF pages contain them.

## 2. Suspicious transaction reporting
- Source: US Treasury / FinCEN, **31 CFR § 1020.320, Reports by banks of suspicious transactions**.
- Edition: **July 1, 2024**, US Code of Federal Regulations.
- Download: https://www.govinfo.gov/content/pkg/CFR-2024-title31-vol3/pdf/CFR-2024-title31-vol3-sec1020-320.pdf
- Terms: https://www.govinfo.gov/about/policies — Public Domain & Copyright Notice; 17 USC §105.
- Same government-work basis as above. Images and unrelated third-party website assets are not included.

GovInfo explains that US government works are generally public domain under 17 USC §105, but government publications can contain third-party copyrighted material. The selected CFR regulatory text is government-authored. Attribution is to Treasury/FinCEN and the US Government Publishing Office; no endorsement is implied.

## 3. Security categorization
- Source: National Institute of Standards and Technology, **FIPS PUB 199, Standards for Security Categorization of Federal Information and Information Systems**.
- Date: **February 2004**.
- Download: https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.199.pdf
- Persistent reference: https://doi.org/10.6028/NIST.FIPS.199
- Terms: https://www.nist.gov/open/license — NIST Technical Series Publications and Fair Use of Other NIST Data/Works.
- This government-authored standard is not Standard Reference Data. NIST grants worldwide royalty-free reprint and derivative-work rights to the extent it asserts foreign rights. Third-party commercial standards are not imported.

**Republished courtesy of the National Institute of Standards and Technology.**

This data/work was created by employees of the National Institute of Standards and Technology (NIST), an agency of the Federal Government. Pursuant to title 17 United States Code Section 105, works of NIST employees are not subject to copyright protection in the United States. This data/work may be subject to foreign copyright.

The data/work is provided by NIST as a public service and is expressly provided “AS IS.” NIST MAKES NO WARRANTY OF ANY KIND, EXPRESS, IMPLIED OR STATUTORY, INCLUDING, WITHOUT LIMITATION, THE IMPLIED WARRANTY OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, NON-INFRINGEMENT AND DATA ACCURACY. NIST does not warrant or make any representations regarding the use of the data or the results thereof, including but not limited to the correctness, accuracy, reliability or usefulness of the data. NIST SHALL NOT BE LIABLE AND YOU HEREBY RELEASE NIST FROM LIABILITY FOR ANY INDIRECT, CONSEQUENTIAL, SPECIAL, OR INCIDENTAL DAMAGES (INCLUDING DAMAGES FOR LOSS OF BUSINESS PROFITS, BUSINESS INTERRUPTION, LOSS OF BUSINESS INFORMATION, AND THE LIKE), WHETHER ARISING IN TORT, CONTRACT, OR OTHERWISE, ARISING FROM OR RELATING TO THE DATA (OR THE USE OF OR INABILITY TO USE THIS DATA), EVEN IF NIST HAS BEEN ADVISED OF THE POSSIBILITY OF SUCH DAMAGES.

## What is stored and changed
- Original PDFs are downloaded to ignored `data/raw/`; none is committed.
- Permitted normalized text chunks, source names, PDF page numbers, URLs, editions, PDF SHA-256 hashes and sparse vector artifacts **are committed** under `data/index/`.
- Modifications during this build: remove headers/print metadata and neighbouring CFR sections; skip NIST front matter; normalize whitespace and line-break hyphenation; split within each page into 110-word windows with 25-word overlap. These are derivative retrieval excerpts, not an official reproduction of the original PDF layout. Build time is recorded in `data/index/index.json`.
- PDF page numbers count from 1 and differ from printed page numbers. Always open the official PDF for full context.
- No PCI DSS, Basel, copyrighted standards extracts, customer records or synthetic regulations are in the corpus.
- `LICENSE` covers original application code only. These source notices and terms remain applicable to the document-derived artifacts.
