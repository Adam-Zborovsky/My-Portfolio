# Which résumé to use

Use the version that best matches the responsibilities in the employer’s posting, not just the title. All versions are one page and keep the same project order: VAM Store → Layover → Orpheus. The summary and skills change; experience and project facts do not.

| Category | Download | Use it for |
| --- | --- | --- |
| Portfolio / General | [CV_Adam_Zborovsky.pdf](../CV_Adam_Zborovsky.pdf) | Portfolio, referrals and direct sharing. Two-column intro; prefer a single-column PDF below for portal uploads. |
| Web / Frontend | [Web PDF](CV_Adam_Zborovsky_Web.pdf) | React/Next.js, frontend, website development, responsive UI and accessibility. |
| Backend / Integrations | [Backend & Integrations PDF](CV_Adam_Zborovsky_Backend_Integrations.pdf) | Backend development, APIs, SQL, integrations and technical implementation. |
| Applied AI / Automation | [AI & Automation PDF](CV_Adam_Zborovsky_AI_Automation.pdf) | Applying LLMs or speech models to products, structured extraction and workflow automation. |
| Mobile | [Mobile PDF](CV_Adam_Zborovsky_Mobile.pdf) | React Native, Expo, Flutter, offline-first apps and mobile sync. |
| Development / QA Automation | [Development & QA PDF](CV_Adam_Zborovsky_Development_QA.pdf) | Development with automated API, unit, or widget testing. Review specialist QA requirements separately. |

The tracker’s title-based suggestion is a starting point, not an eligibility decision. Open the posting before sending. Don’t use these files to track employers, application history, notes, or application-specific edits.

## Regenerate

Edit the [general HTML](../CV_Adam_Zborovsky.html) for shared content and the portfolio layout, [`profiles.json`](profiles.json) for application summaries and skills, or [`application.css`](application.css) for single-column styling. From the repository root, run `python3 Resumes/build.py`. It needs Chromium (or `CHROMIUM=/path/to/chromium`) and Poppler’s `pdfinfo` and `pdftotext`. The build checks that all six PDFs are one tagged A4 page and preserve all eight links. It also checks application reading order in both default and raw text extraction.
