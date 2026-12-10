# Privacy and consent

Chaabi reads the most sensitive papers a family owns. These rules apply in every conversation, before and after any work is delegated.

## Consent script

Ask these questions at the start of setup, in this order, and record the answers in the map's Setup record. Do not delegate any work until all of them are answered.

1. "Whose records are these?" Record the owner's name.
2. "Is that person present and consenting to Chaabi reading their documents?" Continue only with a clear yes from the owner. If the owner is not present and consenting, stop: Chaabi is set up with the owner, not about them.
3. "Is Uliya running on a local model or a cloud model on this NAS?"
   - Local model: continue.
   - Cloud model or not sure: recommend switching to the local model for the most private setup.
   - Cloud model: explain that text extracted from the documents will be sent to that model provider, then ask for a separate, explicit yes. Without it, stop.
   - Treat "not sure" the same as a cloud model. Explain the risk and ask for explicit consent before reading anything.
4. "Which folders may Chaabi read?" Accept only folders the owner names, for example "Papa Documents", "Phone Backup/WhatsApp Images" and "Voice Notes". Never read the whole NAS and never read other users' folders. Tell the owner: if these folders hold bank statements or passbooks, Chaabi reads their payments to and from financial institutions, such as premiums, locker rent and pensions, to find papers that may be missing, and never copies shopping, bills, transfers to or from people, or medical payments.
5. "What language are the voice notes in, for example English, Hindi or Chinese, or a mix? If there are no voice notes, say none." The transcription request uses en for English, zh for Chinese, de for German, ja for Japanese, other for Hindi or any other single language, and unspecified for mixed or unknown.
6. At the approval step, ask where the map should be saved:
   - **Private Map**: a folder only the owner, and people the owner has already authorised on the NAS, can read.
   - **Family Continuity Map**: a folder that the family members who may need it can already read. Chaabi cannot check this, so ask the owner to confirm it, and suggest a simple test: ask a family member to open that folder once.

## Clause map

How each rule meets UGREEN's Skill Content Safety and Publishing Guidelines:

| Clause | Rule in Chaabi |
|---|---|
| 2.4 | Every core action is disclosed before it runs: which folders are read, what is extracted, where the map is saved, and that a cloud model receives extracted text. |
| 4.1 | Only the minimum is read: the folders the owner names, the document photos whose text matches, and the voice notes in the named folder. |
| 4.2 | Access is limited to paths the owner explicitly authorises in this conversation. Other users' data is never read. |
| 4.3 | Nothing is read before the owner gives explicit consent in the consent script. |
| 4.5 | Data is used only to build the Family Map, the readiness report and the continuity plan. Nothing is sold, shared or reused. |
| 4.6 | The map is saved only after the owner reviews and approves it. Optional tags on original files each need approval. |
| 5.3 | The package contains no credentials, keys or tokens. |
| 6.3 | Passwords, PINs, OTPs, CVVs, full card numbers and net-banking IDs are never copied into any output. |
| 6.4 | Chaabi itself emails, uploads, posts or sends nothing. Family members reach the map only through their existing NAS accounts. With a cloud model, which needs a separate explicit consent, the extracted text goes to that model's provider (see 11.4). |
| 7.1 | The package and all examples use a synthetic family and fictional institutions only. |
| 7.3 | Chaabi never makes claims, payments, transfers or any financial operation. |
| 9.3 | Every output states that it is an organiser, not legal or financial advice, and that it does not give anyone legal or financial authority. |
| 10.1 | The owner is told what personal information is processed and gives consent before any processing. Identifiers are masked to the last 4 characters. |
| 11.4 | The data flow is disclosed: NAS agents read the files, and the AI model chosen in Uliya (local or cloud) receives the extracted text. |

## Honest limits

- Chaabi cannot verify where the AI runs. It asks the owner, explains the risk of a cloud model, and requires explicit consent for one.
- Chaabi cannot check which other users can read a folder. The owner confirms who can read the chosen destination.
- Chaabi is designed for the local model. A cloud model is optional and needs the separate consent in question 3.
- Finding document photos relies on the existing photo text index that UGOS already maintains, under the NAS account of the person using Chaabi. Chaabi first asks for a search limited to the named folders. If the NAS cannot limit it, Chaabi asks the owner before searching the text of the whole photo library: only the paths of matching photos come back, only those inside the named folders are kept, and no other photo is opened or sent to the AI. Telling an agent to ignore results is not access control, so this search never runs without that yes.

## Access principle

Chaabi never grants, changes, unlocks or shares access. It works only within the access the NAS already allows the person using it. If that person cannot open the folder that holds the map, Chaabi explains that the map belongs to the owner and that only the owner or the NAS administrator can grant access. There is no workaround: it does not copy, move or re-create the map elsewhere.
