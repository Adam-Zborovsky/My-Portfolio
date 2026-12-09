# Which résumé to use

Use the version that best matches the responsibilities in the employer’s posting, not just the title. All versions are one page and keep the same project order: VAM Store → Layover → Orpheus. The summary and skills change; experience and project facts do not.

| Category | Download | Use it for |
| --- | --- | --- |
| General / Full-Stack | [CV_Adam_Zborovsky.pdf](../CV_Adam_Zborovsky.pdf) | Broad software engineering, full-stack roles, mixed job descriptions, referrals, and unsure matches. |
| Web / Frontend | [Web PDF](CV_Adam_Zborovsky_Web.pdf) | React/Next.js, frontend, website development, responsive UI and accessibility. |
| Backend / Integrations | [Backend & Integrations PDF](CV_Adam_Zborovsky_Backend_Integrations.pdf) | Backend development, APIs, SQL, integrations and technical implementation. |
| Applied AI / Automation | [AI & Automation PDF](CV_Adam_Zborovsky_AI_Automation.pdf) | Applying LLMs or speech models to products, structured extraction and workflow automation. |
| Mobile | [Mobile PDF](CV_Adam_Zborovsky_Mobile.pdf) | React Native, Expo, Flutter, offline-first apps and mobile sync. |
| Development / QA Automation | [Development & QA PDF](CV_Adam_Zborovsky_Development_QA.pdf) | Development with automated API, unit, or widget testing. Review specialist QA requirements separately. |

The tracker’s title-based suggestion is a starting point, not an eligibility decision. Open the posting before sending. Don’t use these files to track employers, application history, notes, or application-specific edits.

## Regenerate

Edit the [general HTML](../CV_Adam_Zborovsky.html) for shared changes and [`profiles.json`](profiles.json) for variant summaries and skills. From the repository root, run `python3 Resumes/build.py`. It needs Chromium (or `CHROMIUM=/path/to/chromium`) and Poppler’s `pdfinfo` and `pdftotext`. Generated PDFs are checked for one-page A4 layout and extractable text before being copied into place.
