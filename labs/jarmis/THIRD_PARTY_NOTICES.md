# Third-party sources and reconstruction notes

- The JARM packet construction, response parsing, and fuzzy-hash implementation are derived from Salesforce JARM at commit a25b74d551d2ef50f2aa20723f24707e0776f608. The upstream BSD 3-Clause license is retained in JARM-LICENSE.txt.
- The original Jarmis dataset is copied from IppSec/Jarmis at commit c6b5c6c3d3f6e0b2b3006532f817ac666b9df2db. It contains 222 records with IDs 0 through 222; ID 168 is absent in that upstream snapshot. All ten malicious records are preserved.
- The API routes and response behavior are reconstructed from IppSec/Jarmis and the public 0xdf analysis. The metadata client intentionally retains the original redirect-following behavior and Gopher adapter required by the machine attack chain.
- The target uses Microsoft's official OMI 1.6.8-0 package and SCXCore 1.6.6-0 provider. OMI 1.6.8-1 is the fixed release for CVE-2021-38647.
- Only SSH (22) and HTTP (80) are exposed as player-facing ports. OMI's 5985/5986 listeners are installed inside the target container and are not published by the Lab image.
