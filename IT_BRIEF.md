# Mustang Compass - student project brief for school IT (draft: review and personalize before sending)

**Who/what:** I am a student building a personal, local study-tracking tool for my own grades.

**What it does:** Reads MY OWN grade and assignment data and stores it in a database on my own computer. It computes trends and missing-work lists.

**What it does NOT do:** No writing to the school system (no grade changes, submissions, or account settings). No password storage. No scraping and no bypassing of filters or network controls. No access to other students' data.

**Current state:** A prototype that works only on a manually imported CSV of made-up sample data. It is not connected to any school system, and no school data has been used.

**What I am asking (nothing is assumed approved):**
1. Is a student-authorized, read-only way to get my own data permitted (official API or export)? Which system holds official grades?
2. Is storing my records locally on my own device permitted?
3. Is sending a minimized summary of my records to an AI service (e.g., Gemini) permitted? Under which account, and is parent consent needed?
4. Is outbound HTTPS to the portal and Google AI endpoints allowed on school Wi-Fi, or does that need approval?

**Privacy design:** see SECURITY.md. The code is available for your review.
