# My AI Usage

I used AI tools as assistants while building EventFlow. I reviewed the suggestions and integrated changes into the project. I used the project tests and checks to verify behavior; AI output was not treated as proof that a feature worked.

## Tools and contributions

- **OpenAI Codex:** Helped inspect the existing repository, implement and debug backend and frontend features, add tests, and update project documentation. Example tasks included event-code handling, API compatibility, database price filters, seat management, and setup troubleshooting.
- **ChatGPT:** Helped reason through requirements and architecture, plan tests, explain implementation choices, troubleshoot issues, and review documentation. Its available project record is a milestone summary, not a full conversation transcript.
- **Claude:** Supported frontend design and implementation, including the procedural 3D venue visual and UI polish. The prompt file contains original prompts, not Claude's full responses or complete conversation.
- **Google Stitch:** Helped generate initial visual design concepts for the EventFlow frontend. The prompt describes the desired screens, theme, and prototype flows; it is not a record of all Stitch output or a complete conversation.

## Examples of AI-assisted work

- Exploring the event booking requirements and API shapes.
- Implementing and reviewing authentication, event management, booking, cancellation, and inventory behavior.
- Developing the React event discovery, booking, and administrator interfaces, including the 3D landing-page visual.
- Troubleshooting Python dependency compatibility and improving setup and assessment documentation.

I checked generated suggestions against the existing code and project requirements. The repository's test report records the automated checks and manual browser checks that were performed. Those records describe the checks run; this file does not claim that AI tools independently verified the application.

## Records and privacy

The available AI records have different levels of completeness:

- **Codex:** Redacted snapshots were created from Codex rollout records, but those JSONL files are not included in this repository. This document does not claim that the snapshots are stored elsewhere. They were redacted and do not represent byte-for-byte original exports.
- The **ChatGPT record** is a summary. It is not a complete transcript.
- The **Claude file** preserves original prompts. It is not a complete transcript.
- The **Google Stitch prompt** is included in the root README. It does not include a complete Stitch conversation or all generated output.

No complete conversation export is included for these tools. Missing conversations have not been recovered or recreated. Redacted Codex snapshots are not included because rollout records can contain personal or confidential conversation and tool details, and redaction may miss some of them. Automated scans cannot guarantee that conversation records are safe for public release.
