# Execution contract

The parent Skill never runs NAS actions itself. It delegates each operation to the agent that owns the action and uses only the real result that agent returns. This contract fixes, for every operation, what must be true first, who does it, what comes back, and what happens when it goes wrong.

## Ground rules

1. Handle every delegation state explicitly:
   - `completed`: use the returned result.
   - `failed` or `cancelled`: mark the step failed and stop every step that depends on it.
   - `waiting_user` or `waiting_approval`: pause and ask the user. Never assume a yes.
2. Never fill a gap with a guess. Facts from a failed step are absent and labelled, never invented.
3. Label an item **Missing** only when the search for it actually ran, read every file in full, and explicitly reported that nothing matched. If the search failed, read only part of the files, or its result does not say, label it **Not searched**.
4. Keep partial results and label them **Partial**. Report what is known, not more.
5. End every run with three lists: done · failed · not checked.

## Conversation 1: Set up Chaabi

Operation numbers identify operations, not their order. `SKILL.md` sets the order. For example, voice notes are transcribed (operation 8) before their non-English sentences are translated (operation 7).

### 1. Consent and privacy
- **Precondition:** The owner is present. Only Set up Chaabi runs this operation; Check our readiness and What if someone is unavailable never ask for consent, the model setting or a voice-note language.
- **Permissions:** None yet. Nothing has been read.
- **Agent and action:** Skill (no delegation). Runs the consent script in `privacy-and-consent.md`.
- **Expected output:** Owner name, consent, model setting, allowed folders, voice-note language or none.
- **Approval:** The owner's explicit yes, plus a separate explicit yes for a cloud model or a "not sure" answer.
- **Failure condition:** No consent, or no explicit yes for a cloud model.
- **Recovery:** Explain why Chaabi cannot continue. Nothing is read.
- **Continue:** Stop.

### 2. Check folder access
- **Precondition:** At least one folder named by the owner.
- **Permissions:** Read access to each named folder for the person running the Skill.
- **Agent and action:** file-agent, `ug-filesystem` `stat` (and `ug-filesystem` `ls` when a listing is needed).
- **Expected output:** The absolute path, and accessible or not accessible, per folder. NAS actions need absolute paths; if the owner gave only folder names, ask once for the full paths, including the destination, and use them in every later operation.
- **Approval:** None.
- **Failure condition:** A folder cannot be opened.
- **Recovery:** Tell the owner which folder could not be opened, and drop it from this run.
- **Continue:** Yes, if at least one folder is accessible. Otherwise stop.

### 3. Find documents and audio
- **Precondition:** At least one accessible folder.
- **Permissions:** Read access to the accessible folders only.
- **Agent and action:** file-agent, `ug-filesystem` `find` (types documents, image and audio; type all again in a voice-notes folder that returned no audio) and `ug-filesystem` `stat` for modified dates.
- **Expected output:** Source list with path, type and last-modified date. An image in a folder that also holds documents is a scanned paper and is read in operation 6 with the photos, unless its file name says it is an identity document; images in image-only folders are left to operation 4.
- **Approval:** None.
- **Failure condition:** The search fails, or a folder returns an empty list.
- **Recovery:** Report "no documents found in" that folder for an empty list. Report the failure for a failed search.
- **Continue:** Yes. Always continue to operation 4, because a family may share only photos. Stop only if operations 3 and 4 both find nothing.

### 4. Find document photos
- **Precondition:** At least one accessible allowed folder. Scans and phone photos of documents can sit in any of them.
- **Permissions:** Read access to the allowed folders only.
- **Agent and action:** photo-agent, `ug-photo` `search-picture` with `ocr-contains` search terms (policy, premium, insurance, beneficiary, nominee, statement, passbook, deposit, deed, mortgage, pension, receipt, Aadhaar, passport, license, identity, बीमा, खाता, पेंशन, 保险, 保单, 受益人, 存单, 房产, 不动产, 养老金, 遗嘱, 身份证, 护照), limited to the allowed folders. If the NAS refuses the folder limit, the owner is asked before the same search runs across the owner's whole photo library; without an explicit yes, photos are not searched. The parent Skill drops every result outside the allowed folders before any later step, and never reads, lists or mentions it.
- **Expected output:** List of candidate photos whose indexed text matches.
- **Approval:** None.
- **Failure condition:** The action is unsupported or fails.
- **Recovery:** Report that photos were not searched. Never open all photos instead.
- **Continue:** Yes.

### 5. Read documents
- **Precondition:** The source list from operation 3.
- **Permissions:** Read access to the listed files.
- **Agent and action:** document-agent, `ug-document` `extract` (schema mixed or contract, content-scope full), in batches of at most 60 files.
- **Expected output:** Per file: item type, institution, reference (last 4 characters only), holder, nominee or beneficiary, dates, amounts with an as-of date, contacts, page; and for lines not in English, the original sentence.
- **Approval:** None.
- **Failure condition:** A file cannot be read, or a batch fails.
- **Recovery:** Label the file **Unreadable** and list it. Keep the facts from files that were read.
- **Continue:** Yes, with **Partial** results.

### 6. Read document photos
- **Precondition:** Candidate photos from operation 4.
- **Permissions:** Read access to those photos only.
- **Agent and action:** photo-agent, `ug-photo` `vision-vlm` with the same field list; `ug-photo` `vision-ocr` as a fallback.
- **Expected output:** The same fields as operation 5, per photo.
- **Approval:** None.
- **Failure condition:** A photo cannot be read by either action.
- **Recovery:** Label the photo **Unreadable**.
- **Continue:** Yes, with **Partial** results.

### 7. Translate non-English sentences
- **Precondition:** An original sentence not in English (at most 2 sentences) supporting a fact.
- **Permissions:** None beyond the sentence itself.
- **Agent and action:** document-agent, `ug-document` `translate` with the sentence in the query and target language en, with no file and no content option. The content option writes the given text as a pre-translated copy, so it is never used.
- **Expected output:** An English translation, labelled as a translation. No copy file is written to the NAS.
- **Approval:** The NAS may ask for approval. If it does, ask the owner.
- **Failure condition:** Translation fails, the owner declines, or the action can only produce a copy file.
- **Recovery:** Keep the original sentence and label the fact **Not translated**.
- **Continue:** Yes.

### 8. Transcribe voice notes
- **Precondition:** Audio files from operation 3.
- **Permissions:** Read access to those audio files.
- **Agent and action:** knowledge-agent, `ug-knowledge` `audio-transcription`, with timestamps. The language is required: en for English, zh for Chinese, de for German, ja for Japanese, other for Hindi or any other single language, unspecified for mixed or unknown. The transcript is not saved to the NAS.
- **Expected output:** A transcript with timestamped segments for each file.
- **Approval:** The NAS may ask for approval. If it does, ask the owner.
- **Failure condition:** Transcription fails, or the NAS refuses the language (on the test NAS only zh, en, de and ja were accepted).
- **Recovery:** Keep the audio, label only that note **Not transcribed**, tell the owner which languages the NAS can transcribe, and list it.
- **Continue:** Yes. Facts from voice notes are always **Unverified** until a document confirms them.

### 9. Cross-check the same item
- **Precondition:** At least two sources describing the same reference number or the same property.
- **Permissions:** Read access to those files.
- **Agent and action:** first document-agent, `ug-document` `qa` (intent extraction, content-scope full) on every policy, account, deposit and investment document and every letter that changes one, asking which nominee each file names, for which reference number and on which page; a letter that changes the nominee of an item in another file describes the same item, and different nominees are a **Conflict**. Then document-agent, `ug-document` `reconcile` on document files with the same reference number or property only. Facts read from photos are compared by the parent Skill.
- **Expected output:** Agreements and differences between the sources.
- **Approval:** None.
- **Failure condition:** The comparison fails.
- **Recovery:** Label the item **Not cross-checked**. Never claim the sources agree.
- **Continue:** Yes.

### 10. Follow the money and search for mentioned items
- **Precondition:** A document, voice note or bank-statement payment mentions an item, such as land papers.
- **Permissions:** Read access to the allowed folders only.
- **Agent and action:** first document-agent, `ug-document` `qa` on the bank statements and passbooks only, asking for the payments and credits to or from financial institutions, never shopping, household bills, transfers to or from people, or medical payments or claim settlements; a payment that matches no item becomes a mentioned item. Then knowledge-agent, `ug-knowledge` `process-materials` with each document file from operation 3 as a path, never a bank statement or passbook, never an image or audio file, asking whether any of them mentions that item.
- **Expected output:** The payments with institution, amount, frequency, latest date and page; then matching file paths with the passage, whether every file was read in full, or an explicit report that nothing matched.
- **Approval:** None.
- **Failure condition:** The statement read fails, or the search fails, reads only part of the files, or does not say whether anything matched.
- **Recovery:** For a failed statement read, write Money trail: not checked and list it under not checked. For a failed search, label the item **Not searched**, never **Missing**.
- **Continue:** Yes. An explicit report that nothing matched, with every file read in full, means **Missing**.

### 11. Preview and approval
- **Precondition:** Operations 2 to 10 have finished, whatever their outcome.
- **Permissions:** None.
- **Agent and action:** Skill (no delegation). Opens the preview with the headline line, then shows up to 3 fixes and the open findings, and asks for the destination (Private Map or Family Continuity Map).
- **Expected output:** The owner's decision and the destination.
- **Approval:** The owner's explicit yes to save, and the choice of destination.
- **Failure condition:** The owner declines.
- **Recovery:** Save nothing. The summary stays in the chat only.
- **Continue:** Stop.

### 12. Save the map
- **Why in parts:** helper agents cannot see the chat. On the test NAS, a save described as "the approved map text", or a content reference, wrote only a title or the voice-note transcripts. A whole 2.6 KB text did arrive intact in one request, but on one line with double quotes dropped, and an append through file-agent failed. So the Skill puts the whole map into one instruction, as one line with the two characters \n wherever a line break belongs, and with no double quotes, dollar signs or backticks.
- **Precondition:** Owner approval and a destination.
- **Permissions:** Write access to the destination folder.
- **Agent and action:** first file-agent, `ug-filesystem` `find` for existing Family-Map files in the destination, to work out the version number and the previous file. Then knowledge-agent, `ug-knowledge` `save-text` with the whole map, written as one line with line-break markers, as the content (never a content reference), the absolute destination folder as the path and filename-hint Family-Map. The save action appends a timestamp to the hint, so a new map never overwrites an existing file.
- **Expected output:** `verified=true` and the output file path, which is the name of this version.
- **Approval:** The built-in approval of the save action.
- **Failure condition:** The save fails or is not approved.
- **Recovery:** Nothing is overwritten and any previous map stays intact. Offer to retry or to choose another folder.
- **Continue:** Stop.

### 13. Confirm the save
- **Precondition:** The output file path from operation 12.
- **Permissions:** Read access to the destination.
- **Agent and action:** file-agent, `ug-filesystem` `stat` on the output file and on the previous map, if there is one, then `ug-filesystem` `cat` to return the first and last 300 characters of the output file.
- **Expected output:** The file exists, with its size and time, and its text matches the approved map.
- **Approval:** None.
- **Failure condition:** The file is not found, is much shorter than the map, or holds a title or description instead of the map.
- **Recovery:** Report "save could not be confirmed" or "save is incomplete", show the approved map in the chat, and stop. Never repeat the save without the owner.
- **Continue:** No further steps depend on it.

### 14. Tag the original files (optional)
- **Precondition:** The owner opted in.
- **Permissions:** Tag permission on the listed originals.
- **Agent and action:** file-agent, `ug-filemgr` `tag-get-by-name` to find the Chaabi tag, then `ug-filemgr` `tag-add-file`. If the tag does not exist, the owner creates it once in File Manager.
- **Expected output:** Tags applied.
- **Approval:** Each tag change needs approval.
- **Failure condition:** Tagging fails or is declined.
- **Recovery:** The map stays valid. Report which files were not tagged.
- **Continue:** Yes.

## Conversation 2 and Conversation 3

### 15. Find and read the latest map
- **Precondition:** The person using the Skill has NAS access to the map folder.
- **Permissions:** Read access to the map folder, granted by the owner or the NAS administrator.
- **Agent and action:** file-agent, `ug-filesystem` `find` for Family-Map files, then `ug-filesystem` `cat`, which reads the newest one.
- **Expected output:** The text of the latest map, with its version and date.
- **Approval:** None.
- **Failure condition:** No access, or no map exists.
- **Recovery:** No access: explain that the map belongs to the owner and only the owner or the NAS administrator can grant access; there is no workaround. No map: offer to run setup with the owner.
- **Continue:** Stop.

### 16. Check for changes
- **Precondition:** The source list in the map.
- **Permissions:** Read access to the allowed folders.
- **Agent and action:** file-agent, `ug-filesystem` `find` for files modified since the map date.
- **Expected output:** New, modified and deleted files.
- **Approval:** None.
- **Failure condition:** The search fails.
- **Recovery:** Run the readiness check from the saved map with the warning "changes not checked".
- **Continue:** Yes.

### 17. Re-check missing items
- **Precondition:** The map lists **Missing** items.
- **Permissions:** Read access to the allowed folders.
- **Agent and action:** knowledge-agent, `ug-knowledge` `process-materials` for each missing item, with each document file in the map source list and each new document file as a path, never a bank statement or passbook, never an image or audio file.
- **Expected output:** Found, or an explicit report that nothing matched with every file read in full.
- **Approval:** None.
- **Failure condition:** The search fails.
- **Recovery:** Keep the item as "last searched" with the map date.
- **Continue:** Yes.

### 18. Ask the original document
- **Precondition:** The source document is listed in the map.
- **Permissions:** Read access to that document.
- **Agent and action:** document-agent, `ug-document` `qa` on that document for the plan question, before the plan is shown. For Temporarily unavailable, the health policy in the map is always asked for its claim steps and helpline.
- **Expected output:** A quoted answer with its page. Every other fact, source ID, readiness score and paper-original location in the plan is copied from the map; a location the map does not give is written "—".
- **Approval:** None.
- **Failure condition:** The document does not answer the question; or the call fails or the document cannot be opened.
- **Recovery:** Not stated: say "Your policy didn't state this; confirm with the insurer" (or the relevant institution). Failed or unreadable: say "Could not read" with the source ID, ask the family to confirm with the institution, and list it under Not checked. A failed read is never presented as something the document does not say.
- **Continue:** Yes.

### 19. Save the report or plan (optional)
- **Precondition:** The user asked to save it.
- **Permissions:** Write access to the chosen folder.
- **Agent and action:** knowledge-agent, `ug-knowledge` `save-text`, with the chosen folder as the path and filename-hint Readiness-Report or Continuity-Plan. The save action appends a timestamp.
- **Expected output:** `verified=true` and the output file path.
- **Approval:** The built-in approval of the save action.
- **Failure condition:** The save fails.
- **Recovery:** The content stays in the chat.
- **Continue:** No further steps depend on it.

## Optional extras after a saved map

### 20. Family Papers album (optional)
- **Precondition:** The map is saved, photo search worked in operation 4, and the owner asked for the album.
- **Permissions:** Album creation in the photo library of the owner; read access to the allowed folders.
- **Agent and action:** photo-agent, `ug-photo` `create-album-condition` with `ocr-contains` for a short list of document terms (policy, premium, insurance, beneficiary, nominee, deed, mortgage, pension, बीमा, पेंशन), no identity terms, file type image, limited to the allowed folders, so new document photos join it by themselves.
- **Expected output:** The album ID and the conditions it was created with. The owner is told that a photo with a listed word on it can still join, so the owner reviews the album once.
- **Approval:** The owner says yes to the album, and the NAS asks for its own approval of the media-library write.
- **Failure condition:** The action is unsupported, fails, or is declined.
- **Recovery:** Report that no album was created, unless the result confirms one with an album ID. The map stays valid.
- **Continue:** Yes.

### 21. Emergency card (optional)
- **Precondition:** The map save is confirmed (operation 13), and the owner asked for the card.
- **Permissions:** Write access to the folder the owner chose for the card.
- **Agent and action:** Skill builds the card from the approved map as the Family Map format describes; then knowledge-agent, `ug-knowledge` `save-text` with filename-hint Emergency-Card in the folder the owner chose for the card.
- **Expected output:** `verified=true` and the output file path.
- **Approval:** The owner approves the card text and its folder, then the built-in approval of the save action.
- **Failure condition:** The owner declines, or the save fails.
- **Recovery:** Nothing is saved, and the card stays in the chat.
- **Continue:** No further steps depend on it.

## Approval points

1. Owner consent.
2. Consent for a cloud model, or for a "not sure" answer.
3. Folder scope.
4. Translation or transcription, when the NAS asks.
5. Approving the map before it is saved.
6. Choosing Private Map or Family Continuity Map.
7. Each optional tag on an original file.
8. Updating the map after files changed.
9. Creating the Family Papers album.
10. Approving the emergency card before it is saved.
