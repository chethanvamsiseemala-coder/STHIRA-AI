

\# STHIRA AI — Round 3A Government Source Research



\*\*Prepared by:\*\* Pooja  

\*\*Role:\*\* Government Integration and Report Engine  

\*\*Scope:\*\* Andhra Pradesh property due diligence



\## 1. Research conclusion



During this research, no property-level government API with documented permission for automated access was verified.



STHIRA AI therefore uses a user-assisted verification approach. Users can open official portals, perform permitted searches themselves, and provide downloaded records or references for analysis.



The application must not claim that a property has been verified live unless an authorized integration actually performs that check.



\## 2. Government sources reviewed



| Source | Official URL | Relevant information |

|---|---|---|

| AP MeeBhoomi | https://meebhoomi.ap.gov.in/ | Land records and land-related information |

| AP Registration and Stamps | https://registration.ap.gov.in/igrs | Registration services and records |

| AP Section 22-A — West Godavari | https://westgodavari.ap.gov.in/prohibited-properties-u-s-22a-registration/ | District prohibited-property notices and downloads |

| AP Section 22-A — Kadapa | https://kadapa.ap.gov.in/notice\_category/prohibited-lands-u-s-22-a1-e-of-registration-act-1908/ | District notices and related government orders |

| AP RERA | https://rera.ap.gov.in/RERA/Views/Project.aspx | Registered project information |

| APDPMS | https://portal.apdpms.ap.gov.in/ | Building and layout permission services |

| AP CDMA | https://cdma.ap.gov.in/services/online-services/ | Municipal property tax and mutation services |

| Puramithra | https://emunicipal.ap.gov.in/services | Municipal property services |

| AP Bhunaksha | https://bhunaksha.ap.gov.in/bhunakshalpm/28/index.jsp | Cadastral maps and spatial information |

| Local Government Directory | https://data.gov.in/catalog/local-government-directory-lgd | Administrative and local-body identifiers |



\## 3. Observed information and limitations



\### MeeBhoomi

\- Official Andhra Pradesh land-record portal.

\- Relevant for land and survey-related checks.

\- Exact API schema, rate limits, reuse licence and automated access permission were not verified.



\### Registration and Stamps

\- Official registration department portal.

\- Registration workflows may involve user login and CAPTCHA.

\- No authorized public EC API or automated retrieval permission was verified.



\### Section 22-A

\- District portals publish prohibited-property notices and related documents.

\- West Godavari provides mandal-wise notice/download links.

\- Historical notices must not be treated as proof of current property status.

\- Per-document publication dates, reuse permissions and automation permissions require individual verification.



\### AP RERA

\- Project information includes registration identifiers, promoter, district, mandal, village, survey details, project status and approval/document sections.

\- A mobile-number field is displayed.

\- Public API authorization, rate limits and reuse permissions were not verified.



\### APDPMS

\- Official building and layout permission portal.

\- Portal notices indicate transition from APDPMS 1.0 to APDPMS 2.0.

\- A public property-level API was not verified.



\### Municipal services

\- CDMA and Puramithra list services such as property tax dues, mutation and application status.

\- Individual services may require citizen login or registration.

\- Public API and automated access permission were not verified.



\### Bhunaksha

\- Provides cadastral map-related information.

\- Public API, download licence, rate limits and automated access permission were not verified.



\### Local Government Directory

\- Provides administrative and local-body codes and names.

\- Useful for normalizing geographic identifiers.

\- It is not a property ownership or title verification database.



\## 4. Integration decision



Until written authorization or official API documentation is available:



1\. Use official source links.

2\. Ask users to perform searches on the official portals.

3\. Allow users to upload or provide relevant records.

4\. Record source name, retrieval date and evidence references.

5\. Clearly distinguish user-provided evidence from live government verification.

6\. Preserve missing and unverified information as unknown.

7\. Never bypass CAPTCHA, login controls or payment restrictions.



\## 5. Unverified items



The following remain unverified unless confirmed through official documentation or written authorization:



\- Property-level API availability.

\- API authentication and credentials.

\- Rate limits and request quotas.

\- Automated download permissions.

\- Bulk data reuse and redistribution licences.

\- Record publication/update schedules.

\- Legal permission to reproduce government records.



\## 6. Implementation status



\- Government source registry: implemented in the assigned connector module.

\- Government source preparation: user-assisted workflow implemented.

\- Property-specific checklists: implemented for five property types.

\- Valuation engine: implemented using user-supplied rates and comparable values.

\- PDF investigation report generator: implemented.

\- Automated tests: 23 tests passed.

\- Live government property retrieval: not tested or claimed.



\## 7. Important disclaimer



STHIRA AI provides preliminary property due-diligence assistance. It does not replace certified legal advice, official government records, a registered surveyor, or a professional property valuation.



