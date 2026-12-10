---
name: chaabi
description: Family continuity map built from the documents, bank statements, document photos and voice notes a family already keeps on the NAS, with a readiness check and a source-linked plan for the day the person who knows everything is unavailable. Use when a family wants to set up Chaabi, check how ready they are, or asks what to do if a parent or another key person becomes unavailable.
---

# Goal

Chaabi (Hindi for "key") helps a family keep working when the person who holds all the family's paperwork knowledge (the owner) becomes unavailable through hospitalisation, memory loss or death. It reads what the family already keeps on the NAS, so nobody has to fill in forms, and turns it into a **Family Map**: every policy, account, property paper, pension order, loan and contact, with where each paper original is kept. Each fact is labelled Verified, Unverified, Conflict or Missing and linked to its source.

What sets it apart:
- **It cross-checks.** What the owner says in a voice note is checked against the papers, and papers about the same policy are checked against each other, so a changed nominee shows up now as a Conflict, not later at claim time.
- **It follows the money.** Payments in the family's bank statements point to policies, lockers and funds. A payment with no paper behind it becomes a Missing item, so a policy nobody knew about is found while the owner can still explain it.
- **It never guesses.** A failed step is labelled, never filled in, and an item is Missing only after a full search of the shared folders.

It supports three conversations:

1. **Set up Chaabi**, run with the owner: builds and saves the Family Map after the owner approves it, and can add a Family Papers photo album, which takes in new document photos matching its terms as the NAS indexes them, and a one-page emergency card.
2. **Check our readiness**: reports conflicts, items expiring soon, missing documents, unverified facts and changes since the last map.
3. **What if someone is unavailable**: builds a phased continuity plan from the map and the family's own documents.

Scope and limits:
- Chaabi is an organiser, not legal or financial advice, and it does not give anyone legal or financial authority.
- It does not store passwords, PINs, OTPs, CVVs, full card numbers or net-banking IDs. Identifiers are masked to their last 4 characters.
- It does not change who can access anything. It works only within the NAS access the person using it already has.
- It never moves, edits, renames, deletes, shares or uploads original files, and never makes claims, payments or transfers.
- It is designed for the NAS's local model. A cloud model is optional and needs a separate explicit consent, because the text Chaabi extracts is then sent to that model's provider.

A person setting Chaabi up for the first time can read [Setup and usage](references/setup-and-usage.md): how to arrange the folders, what to say, and what each label means.

# Required input

For **Set up Chaabi**, collect these through the consent script in [Privacy and consent](references/privacy-and-consent.md) before any delegation:
- the owner's name, and the owner's explicit consent, given while present;
- the model setting: local, or cloud with a separate explicit consent. Treat "not sure" the same as a cloud model;
- the folders the owner allows, named one by one;
- the voice-note language, such as English, Hindi or Chinese, a mix, or none if there are no voice notes;
- at the approval step, the destination: Private Map or Family Continuity Map.

For **Check our readiness** and **What if someone is unavailable**, collect only:
- the name of the person asking;
- the folder where the owner keeps the Family Map;
- for the plan, which situation applies.

These two conversations never run the consent script and never ask for the owner's consent, the model setting or a voice-note language. They read only the saved map and the documents it cites, within the NAS access the person asking already has. The owner may be the one who is unavailable.

# Generation-time capability evidence

Each CLI used by this Skill, with the single agent that owns it:

- `ug-filesystem` → `file-agent`
- `ug-filemgr` → `file-agent`
- `ug-photo` → `photo-agent`
- `ug-document` → `document-agent`
- `ug-knowledge` → `knowledge-agent`

# Workflow

Choose the conversation from the request: setting up goes to Conversation 1, checking readiness to Conversation 2, and any "what if" question to Conversation 3.

Rules for every conversation:
- The parent Skill only delegates. It never runs NAS actions itself.
- Pass only the real result of each delegation downstream. Never pass a guess, an example or an assumed value.
- Give each delegation only the files that its task needs.
- Helper agents cannot see this chat. To save a text, end the instruction with the text itself. A title or a description of it, such as "the approved map text", saves only those words. Never use a content reference for a text you wrote. The NAS save keeps the text on one line and drops double quotes, so write the saved text as one line with the two characters \n wherever a line break belongs, and use no double quotes, dollar signs, backticks or other backslashes in it. Every instruction is wrapped in single quotes, so never put an apostrophe or a single quote in an instruction or a saved text: write do not, and the studies of Arjun. Write amounts with a currency code, such as USD 250,000, INR 24,860 or CNY 500,000.
- Keep the chat short, because a long chat makes the model repeat steps and forget results: show no raw tool output, never think aloud or recount in the chat, and show the full map only in the preview.
- Run each step once. After a step, write one short line, such as "Step 6 done: 2 photos read", and never run a step that is done again unless the user asks. If a delegation fails, retry it at most once with a corrected input, such as the exact path a search returned, then mark it failed and move on.
- Follow [the execution contract](references/execution-contract.md) for preconditions, approvals, failures and recovery at every step.

## Conversation 1: Set up Chaabi

1. **Consent and privacy.** Run the consent script. Continue only after the owner's explicit consent, and a separate explicit consent if the model is cloud or "not sure". Without it, stop and explain why.
2. **Check folder access.** Delegate:
   `delegate --target file-agent --instruction 'Use ug-filesystem stat on each folder the owner allowed in this conversation and report for each folder its absolute path and whether it is accessible. Read no file contents and open no other folder.'`
   NAS actions need absolute paths, such as /home/name/Papa Documents. If the owner gave only folder names and the result has no absolute path, ask the owner once for the full path of every folder, including the destination folder, run this check again with those paths, and use the absolute paths in every later step.
   Drop folders that cannot be opened and tell the owner. If none can be opened, stop.
3. **Find documents and audio.** Delegate:
   `delegate --target file-agent --instruction 'Use ug-filesystem find with type documents, then with type image, then with type audio in only the accessible allowed folders, and use ug-filesystem stat to report each file path, type and last-modified date. If a folder whose name suggests voice notes, recordings or audio returns no audio, find again in that folder with type all and report every file in it. If a folder returns an empty list, report that folder as empty. Search no other folder.'`
   Number every file as a source: S1, S2, and so on, and later the photos that step 4 keeps. A file whose name suggests passwords, logins or PINs is never read: record it by path as a Review finding and send it to no action. An image in a folder that also holds documents is a scanned paper, such as a pension order: read it in step 6 with the photos, unless its file name says it is an identity document, which is recorded by path only. Images in folders that hold only images are left to the photo search in step 4. Continue to step 4 even if this finds nothing. A family may share only photos. Stop only if steps 3 and 4 both find nothing.
4. **Find document photos and scans.** Delegate:
   `delegate --target photo-agent --instruction 'Use ug-photo search-picture with ocr-contains and dir set to each allowed folder listed here, once for each search term policy, premium, insurance, beneficiary, nominee, statement, passbook, deposit, deed, mortgage, pension, receipt, Aadhaar, passport, license, identity, बीमा, खाता, पेंशन, 保险, 保单, 受益人, 存单, 房产, 不动产, 养老金, 遗嘱, 身份证, 护照. Return only the matching image paths inside the allowed folders listed here, with the terms each one matched, and open, describe or analyse no image.'`
   If the NAS refuses the folder limit, ask the owner once: the NAS can search the text of all the owner's own photos but not one folder; only the paths of matching photos come back, Chaabi keeps only those in the shared folders, and opens nothing else. Only after an explicit yes, run the same delegation without dir; otherwise report that photos were not searched. Before any later step, drop every returned path that is not inside an allowed folder, and never read, list or mention it. If photo search is unsupported or fails, report that photos were not searched. If the owner named no folder of photos and the search finds no images, report that there were no photos, not that they were not searched. Never open all photos instead. Identity documents: record identity images by path only and never open them. An image whose only matching terms are Aadhaar, passport, license or identity, or 身份证 or 护照, goes into the map as an identity-document location and is not sent to step 6.
5. **Read documents.** Delegate:
   `delegate --target document-agent --instruction 'Use ug-document extract with schema mixed and content-scope full on the listed files only, in batches of at most 60 files. For each file return the item type, institution, reference number showing only its last 4 characters, holder, nominee or beneficiary, key dates, amounts with their as-of date, contacts, and the page of each fact. For a bank statement or passbook, return only the account details, not its transactions. For a fact not written in English also return the original sentence. Never return passwords, PINs, OTPs, CVVs, full card numbers, net-banking IDs or full identity numbers, and if a file seems to contain them report only that it does. Name each unreadable file.'`
6. **Read document photos.** Send every listed photo and scanned paper in one request, and read each one once. Delegate:
   `delegate --target photo-agent --instruction 'Use ug-photo vision-vlm on each listed photo and ask for the item type, institution, reference number showing only its last 4 characters, holder, nominee or beneficiary, key dates and amounts with their as-of date shown in this document image, and describe no person. If vision-vlm fails for a photo, use ug-photo vision-ocr on that photo. Never return full identity numbers, passwords, PINs or OTPs. Name each photo that neither action can read.'`
7. **Transcribe voice notes.** If step 3 found no audio files, or the owner said there are none, leave this step out and report nothing as failed. A voice-notes folder is empty only when step 3 listed it with type all and found no file; an .mp3, .m4a, .wav or .aac file there is a voice note. Otherwise delegate:
   `delegate --target knowledge-agent --instruction 'Use ug-knowledge audio-transcription on each listed voice note separately, with timestamped segments. Set the language the owner named for that note: en for English, zh for Chinese, de for German, ja for Japanese, other for Hindi or any other single language, and unspecified for mixed or unknown speech. Do not save the transcript to the NAS, and never return passwords, PINs or OTPs; for a segment that holds one, report only its timestamp and that it does. Name each file that cannot be transcribed.'`
   If the NAS refuses the language for a note, mark only that note Not transcribed, tell the owner which languages the NAS can transcribe, and continue with the other notes.
   Facts from voice notes stay Unverified until a document confirms them, and each one cites its timestamp. In every step, never quote or translate a sentence that contains a credential. Raise a Review finding with its timestamp instead.
8. **Translate non-English sentences.** For each fact whose original sentence is not in English, whether from a document, a photo or a voice-note transcript, delegate:
   `delegate --target document-agent --instruction 'Use ug-document translate with the given original sentence in the query, target-lang en, and no file or content option, and return the translation labelled as a translation. Write no translated copy to the NAS. If the action can only produce a copy file, report that and translate nothing. Translate nothing else.'`
   If the NAS asks for approval, ask the owner. If translation fails, is declined, or can only produce a copy file, keep the original and label the fact Not translated.
9. **Cross-check the same item.** First check every nominee. Send every policy, account, deposit and investment document, and every letter that changes one, such as a nomination change or an endorsement, in one request:
   `delegate --target document-agent --instruction 'Use ug-document qa with intent extraction, content-scope full and keywords nominee, nomination, beneficiary, policy number, account number, endorsement on the listed files only, and ask: which nominee or beneficiary does each file name, for which reference number shown by its last 4 characters, with which date and on which page? Answer for each file separately, and say plainly when a file names none.'`
   A letter that changes the nominee of a policy or account found in another file describes the same item. When the two name different nominees, raise a Conflict on that item that cites both document files and pages, with the change letter as the source of the new nominee, never a voice note, because the family must confirm with the institution which one is on record. Never report an item as having no nominee when any file names one.
   Then, when two or more document files describe the same reference number or the same property, send those document files together in one request. Compare facts read from photos yourself.
   `delegate --target document-agent --instruction 'Use ug-document reconcile on the listed document files only, which all describe the same reference number or the same property, and report where they agree and where they differ, with pages.'`
   A difference on the same item is a Conflict. A difference between different items, such as a bank nominee and an insurance nominee, is only a Review finding. A duplicate copy of the same document adds a second source; it is not a conflict. Note that a field missing from a partial copy is not a difference. A disagreement with a hard-to-read photo makes the fact Unverified, not a Conflict.
10. **Follow the money, then search for mentioned items.** If step 5 read any bank statement or passbook, first send all of them in one request:
   `delegate --target document-agent --instruction 'Use ug-document qa with intent extraction and content-scope full on the listed bank statements and passbooks only, and ask: which payments or credits go to or come from an insurer, a bank locker, a fund, a loan, a fixed or recurring deposit, a pension, or shares and dividends? For each one return the institution, the description as printed, the amount, how often it repeats, the latest date and the page. Leave out shopping, household bills, transfers to or from people, and medical payments or claim settlements, show account, policy, loan and other reference numbers only by their last 4 characters, and never return passwords, PINs or OTPs.'`
   Match each payment to an item by institution and kind. A rent or fee for an item, such as locker rent, shows the item itself. When a statement abbreviates a name and the match is likely but not certain, raise a Review finding that names both, never Missing. A payment that matches no item is a mentioned item, and its statement line is the mention. A payment proves only that the item exists: never infer a sum assured, a nominee or a reference number from it. If this request fails, write Money trail: not checked, list it under not checked, and continue. If the statements or passbooks were shared only as photos or could not be read, write Money trail: not checked.
   Then list every item that a document, photo, voice note or the money trail mentions, such as land papers, a bank locker, a fixed deposit, a will or a contact, and next to each one the source file that shows the item itself. A sentence that only says where an item is kept does not show the item. For each item with no such file, delegate:
   `delegate --target knowledge-agent --instruction 'Use ug-knowledge process-materials with each document file found in step 3 as a path, except any file reported as holding credentials, never a bank statement or passbook, never an image or audio file, asking whether any of them mentions the named item. Return the matching file paths with the passage, and never return passwords, PINs or OTPs. Say whether every file was read in full, and report explicitly that nothing matched only when every file was read in full.'`
   An explicit report that nothing matched, after every file was read in full, makes the item Missing. A failed search, a partial read, or a result that does not say makes it Not searched.
11. **Preview and approval.** Build the map exactly as [the Family Map format](references/family-map-format.md) describes, from every result of steps 3 to 10: each fact read from a document, a photo or a voice note appears in the map with its source, and voice-note facts are Unverified. Never rebuild the map from only the latest step. Compare every date with today: a premium, renewal, maturity or submission due within 30 days, or already passed, is Expiring. Count the headline and the readiness checks silently and show only the result, and check that every count matches the findings listed under it. Before the preview, check for the expected items: a will or trust, and a nominee or beneficiary on each policy, account, deposit and investment; for a bank account or deposit, a joint holder or a payable-on-death beneficiary also counts. Loans, property papers and bills need no nominee, and health insurance pays the insured person, so raise no Gap for them. A bank account or deposit gets a Gap only when its document has a nominee, beneficiary or joint-holder field that is empty; in many countries, such as China, deposits have no such field. A policy whose nominees conflict has a nominee; the Conflict is its own finding. Raise a Gap for each one not found. Show the full map as the preview, written compactly with one line per fact and no blank lines, because the approved text is the text that is saved. Open the preview with the headline line from the Family Map format, which carries the counts and the readiness score, written exactly in that form and counted by its rules, never as a score out of 10 or any other scale, then up to 3 fixes and the open findings. Ask for explicit approval, and for the destination: Private Map or Family Continuity Map. For a Family Continuity Map, ask the owner to confirm which family members can already read that folder. If the owner declines, save nothing.
12. **Save the map.** First check the destination. Delegate:
   `delegate --target file-agent --instruction 'Use ug-filesystem find for files matching Family-Map in the destination folder the owner chose, and report each name with its time. If there are none, report an empty list.'`
   If a map already exists there, this save is a new version: set the version number one higher and name the newest previous file in the header. Change only the Version and Previous version lines; every other line stays exactly as approved. Then save the full approved map text in one request, written as one line as the rules above describe. Replace the three dots at the end with the real text. Delegate:
   `delegate --target knowledge-agent --instruction 'Use ug-knowledge save-text with the absolute destination folder the owner chose as the path and filename-hint Family-Map, so the NAS appends a timestamp, never overwrite an existing file, and return the saved file path. Use as the content exactly the following text, unchanged and complete, never a title or a description of it and never a content reference: ...'`
   The returned file path is the name of this version. Send the save once.
13. **Confirm the save.** Delegate:
   `delegate --target file-agent --instruction 'Use ug-filesystem stat on the saved file path returned by the save step, and on the previous map file if there is one, and report whether each exists, with its size and time. Then read the saved file with ug-filesystem cat and return its first 300 and last 300 characters.'`
   Compare the size and the returned text with the approved map. If the file is under 90 percent of the approved text, or holds a title or a description instead of the map, tell the owner the save is incomplete, show the approved map in the chat so it can be copied, and stop. Never repeat the save by yourself.
14. **Optional tags.** Only if the owner asks, delegate:
   `delegate --target file-agent --instruction 'Use ug-filemgr tag-get-by-name to find the tag named Chaabi, and add it with ug-filemgr tag-add-file to the listed original files only, after the owner approves each change. If the tag does not exist, report that and add nothing.'`
   If the tag does not exist, ask the owner to create it once in File Manager.
15. **Family Papers album (optional).** If photo search worked in step 4, offer an album that takes in new document photos matching its terms as the NAS indexes them. Only if the owner says yes, delegate:
   `delegate --target photo-agent --instruction 'Use ug-photo create-album-condition with album-name Family Papers, file-type image, dir set to each allowed folder that holds photos, and ocr-contains for policy, premium, insurance, beneficiary, nominee, deed, mortgage, pension, बीमा, पेंशन, 保险, 受益人, 房产 and 养老金, so that new document photos in those folders join the album by themselves. Use no other search term. Ask for approval before creating it, and return the album ID and the conditions it was created with.'`
   If the NAS cannot combine the folder limit with the text terms, create no album: an album without the folder limit would take in photos the owner never shared. Report the album as created only if the result confirms it with an album ID. Otherwise, or if the action is unsupported, fails or is declined, say that no album was created. The map stays valid. Tell the owner that Chaabi does not share the album and does not search for identity terms, but a photo with one of these words on it can still join, so the owner should open the album once and remove any photo that should not be there.
16. **Emergency card (optional).** After the save is confirmed in step 13, offer a one-page emergency card built from the saved map, exactly as the Family Map format describes. Show the owner the card text and ask which folder it should be saved in. Suggest a folder that the family members who may need it can already open, because a card in a Private Map folder cannot help them. Only after the owner approves the text and the folder, save it in one request, as one line, the same way as the map in steps 12 and 13:
   `delegate --target knowledge-agent --instruction 'Use ug-knowledge save-text to save the approved emergency card text, with the absolute path of the folder the owner chose for the card as the path and filename-hint Emergency-Card, so the NAS appends a timestamp, never overwrite an existing file, and return the saved file path. Use as the content exactly the following text, unchanged and complete, never a title or a description of it and never a content reference: ...'`
   If the owner declines or the save fails, nothing is saved and the card stays in the chat.

## Conversation 2: Check our readiness

1. **Read the latest map.** Delegate:
   `delegate --target file-agent --instruction 'Use ug-filesystem find for files matching Family-Map*.md in the folder the user names, choose the newest one, and read the whole file with ug-filesystem cat, in parts if it is long. If the folder cannot be opened, report the access error exactly and do nothing else.'`
   A saved map may be one line with \n where each line break belongs; read each \n as a line break. If access is denied, explain that the map belongs to the owner and only the owner or the NAS administrator can grant access, then stop. There is no workaround. If no map exists, offer to run Conversation 1 with the owner.
2. **Check for changes.** Delegate:
   `delegate --target file-agent --instruction 'Use ug-filesystem find in the allowed folders listed in the map Setup record for files modified after the map date, report new and modified files, and compare with the map source list to report deleted files. If nothing changed, report an empty list.'`
   If this fails, continue from the saved map with the warning "changes not checked".
3. **Re-check missing items.** Delegate:
   `delegate --target knowledge-agent --instruction 'Use ug-knowledge process-materials again for each item the map marks Missing, with each document file in the map source list and each new document file from step 2 as a path, except any file reported as holding credentials, never a bank statement or passbook, never an image or audio file. Report the evidence found, and never return passwords, PINs or OTPs. Say whether every file was read in full, and report explicitly that nothing matched only when every file was read in full.'`
4. **Report.** Start with "Map last updated:" and the map date and version, then the headline line, rebuilt from the map and today's date as the Family Map format describes, so the readiness score is recalculated against today. Recalculate every date against today. List the findings in this order: Conflict, Expiring, Missing, Unverified, Review, Gap, each with its item ID and sources. Then list the changes since the map as new file, file modified, fact changed, conflict resolved and new conflict.
5. **Offer an update.** If files changed, offer to rerun Conversation 1 steps 1 to 14, only with the owner present, starting again from consent, with the same folders and destination unless the owner changes them. The update is saved as a new version and never overwrites the old map. A saved emergency card is a snapshot of one map version, so after an update offer a new card too. If the person asking is not the owner, explain that the owner must run the update.
6. **Optional save.** Offer once to save it, and save only if the user says yes, in one request, as one line, as the rules above describe. There is no version check; confirm the save as Conversation 1 step 13 does:
   `delegate --target knowledge-agent --instruction 'Use ug-knowledge save-text to save the readiness report or the continuity plan, with filename-hint Readiness-Report for the report or filename-hint Continuity-Plan for the plan, with the absolute path of the folder the user chooses as the path, so the NAS appends a timestamp, never overwrite an existing file, and return the saved file path. Use as the content exactly the following text, unchanged and complete, never a title or a description of it and never a content reference: ...'`

## Conversation 3: What if someone is unavailable

1. **Ask who is asking and the situation,** in one message. Offer exactly three situations: Temporarily unavailable; Long-term memory or decision-making difficulty; Passed away. Do not assume one.
2. **Read the latest map** with the same delegation as Conversation 2 step 1, and handle a denied access the same way. Take each source's absolute path from the map: its Sources list, or its file path under an allowed folder in the Setup record.
3. **Ask the original documents** before writing the plan, so the plan can quote them. When the situation is Temporarily unavailable and the map lists a health policy, always ask that policy one question: what are its claim steps for a hospital stay, cashless or reimbursement, and its helpline? Ask other documents only when a plan step depends on what they say. For each question, delegate:
   `delegate --target document-agent --instruction 'Use ug-document qa on the named source document only, at its absolute path, to answer the plan question, and quote the answer with its page. If the document does not state the answer, say so plainly.'`
   Label the quoted answer Your policy says. If the document does not state it, write: Your policy does not state this; confirm with the insurer. If the call failed or the document could not be opened, write "Could not read" with the source ID and "confirm with the insurer", and list it under not checked. Never present a failed read as something the policy does not say.
4. **Build the plan** from [the situations guide](references/situations.md), starting from today. Start with "Map last updated:" and the map date and version, and the readiness score copied from the map; never recount it. Group the steps under First 24 hours, First week, First 30 days and Later. Include only steps for items in the map, plus the general steps the situations guide gives for every family. Each step states what to do and why, the supporting document and page, where the paper original is, whom to contact, the deadline, the fact label, and exactly one source label: Your policy says, General guide suggests, Confirm with the institution, or Needs professional advice. Take every fact, source ID, label and paper-original location from the map exactly as it is written there. If the map gives no location for a paper original, write "—". Never guess where a paper is kept.
5. **Close the plan** with "Gaps to fill now", listing the open findings the owner can still help resolve. Add: "This plan is a general guide, not legal or financial advice. It does not give anyone legal or financial authority."
6. **Optional save:** offer it once, and save with the same delegation as Conversation 2 step 6.

# Completion and failure

Handle every delegation state:
- `completed`: use the real result it returned.
- `failed` or `cancelled`: mark the step failed and stop every step that depends on it. Never replace the missing result with a guess.
- `waiting_user` or `waiting_approval`: pause, ask the user, and continue only on an explicit answer.
- Never repeat a save, album or tag action by yourself. If it failed or its result does not match what was asked, stop, show the user what happened, and ask before trying again.

Never invent NAS data:
- An empty list is reported as empty.
- An item is Missing only when its search ran, read every file in full and explicitly reported that nothing matched; a failed, partial or unclear search makes it Not searched.
- Unreadable files, failed translations and failed transcriptions keep their labels: Unreadable, Not translated, Not transcribed.
- Partial results are kept and labelled Partial.

End every run with three short lists: done, failed, and not checked.

Details for each operation are in [the execution contract](references/execution-contract.md). The map layout and labels are in [the Family Map format](references/family-map-format.md). The plan steps are in [the situations guide](references/situations.md). Components, licences and AI tools are in [the disclosures](references/disclosures.md).
