# Security and privacy design

| Rule | How it is met | Verified? |
|---|---|---|
| Read-only toward school | App only reads a CSV file; no school connection exists | Yes (code review; no network code besides optional Gemini) |
| No credentials stored | App never asks for or stores passwords | Yes |
| AI tools cannot write | All model-facing tools are `get_*`; whitelist + argument filter | Yes (tests) |
| Records vs AI notes separated | `origin` column limited to `user` / `ai_inference` | Yes (test) |
| No duplicates on re-import | Upsert by school ID | Yes (test) |
| Export and delete | `export`, `delete --yes` | Yes (test) |
| Encrypted at rest | Optional SQLCipher; refuses silent fallback | Partly (fallback tested; encryption itself not tested) |
| Minimal data to AI | Tool outputs omit name, ID, teachers | By design; review before use |

## Not covered
Network security of the Gemini call, secure disk wiping, malware on the host, and legal compliance. Whether student records may go to an external AI is a school/parent decision.
