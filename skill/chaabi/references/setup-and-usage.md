# Chaabi (चाबी)

**The key to everything Papa knew.** Chaabi turns the documents, document photos and voice notes a family already keeps on its UGREEN AI NAS into a **Family Map**: every policy, account, property paper, pension, loan and contact, with where each paper original is kept. Each fact is labelled and linked to its source file and page, or to the moment in a voice note. Chaabi then checks how ready the family is, and builds a plan for the day the person who knows everything is unavailable. Nobody fills in a form.

## Before you start

1. Put the family's papers in folders on the NAS. Any folder names work, for example:
   - a documents folder: PDF and Word files, scans, and bank statements or passbooks;
   - a phone-photo folder: photos of policies, notices, statements and receipts;
   - a voice-notes folder: audio of the owner explaining where things are.
   Any of the three can be missing. A document sentence in another language keeps its original next to an English translation. The NAS transcribes voice notes in English, Chinese, German or Japanese; a note in another language, such as Hindi, is kept and marked Not transcribed.
2. Add the phone-photo folder to the photo library, and wait until UGOS has finished indexing it. Chaabi finds document photos by the text inside them, and never opens any other photo.
3. Create a folder for the map, for example `Family/Chaabi`, that the family members who may need it can already open.
4. Set Uliya to the local model if you can. A cloud model also works, after a separate explicit yes.

## Try it

### 1. Set up Chaabi (with the owner)

Say "Set up Chaabi for my family". Before anything is read, Chaabi asks:

| Chaabi asks | Example answer |
|---|---|
| Whose records are these? | Mine, Ramesh Sharma. |
| Is that person present and consenting? | Yes, I am here and I consent. |
| Is Uliya on a local or a cloud model? | Uliya runs on the local model on this NAS. A cloud or "not sure" answer brings one more question: a separate explicit yes. |
| Which folders may Chaabi read? | Papa Documents, Phone Backup/WhatsApp Images and Voice Notes. |
| What language are the voice notes in? | English, or none if there are no voice notes. |

Chaabi then reads only those folders and shows a preview. The preview opens with one headline line in this form: "Found [items] items in [files] files · Conflict [n] · Expiring [n] · Missing [n] · Unverified [n] · Readiness: [passed] of [checks] checks · [photos] photos left unopened". Below it come up to 3 fixes and every open finding.

Along the way, Chaabi cross-checks and follows the money. Papers about the same policy are compared, so a changed nominee shows up as a Conflict. Each payment in a shared bank statement is matched to a paper, and a payment with no paper behind it, such as a premium to an insurer whose policy is in no folder, becomes a Missing item.

Say "Yes, save it", then choose a **Private Map** or a **Family Continuity Map** and its folder. The map is saved as a new file whose name starts with `Family-Map` and ends with a timestamp, so no earlier map is ever overwritten. Chaabi can then offer two extras, each saved only after you approve it:
- a **Family Papers** photo album that takes in new document photos matching its terms as the NAS indexes them;
- a one-page **emergency card** that family members can read on a phone.

### 2. Check our readiness (owner or a family member who can open the map)

Say "Check our readiness. The map is in Family/Chaabi". You get the conflicts, deadlines within 30 days, papers that are mentioned but missing, facts only a voice note supports, and what changed since the map was saved. If files changed, the owner can save an updated map as a new version.

### 3. What if someone is unavailable?

Say "What if Papa is in hospital? The map is in Family/Chaabi". Chaabi asks which situation applies: temporarily unavailable, long-term memory or decision-making difficulty, or passed away. It then builds a plan for the first 24 hours, the first week, the first 30 days and later. Each step quotes the family's own documents where it can, such as the claim steps on page 6 of a health policy.

## What the labels mean

- **Verified**: read clearly from a document or a document photo.
- **Unverified**: stated only in a voice note, or hard to read.
- **Conflict**: the same item disagrees across sources, such as two different nominees or beneficiaries on one policy.
- **Missing**: mentioned somewhere, and a full search of the shared folders found nothing.
- **Not searched**, **Unreadable**, **Not translated**, **Not transcribed**: a step failed, so nothing is claimed. A failed search is never reported as Missing.

## Privacy

- It reads only the folders the owner names, and only after the owner's consent.
- It opens only photos whose indexed text matches a document term. A photo whose only matching text is an identity term, such as a passport, is recorded by location only and never opened.
- From bank statements it keeps only payments to and from financial institutions, such as premiums, locker rent and pensions; never shopping, bills, transfers to or from people, or medical payments.
- Identifiers are masked to their last 4 characters. Passwords, PINs and OTPs are never copied.
- With the local model, everything stays on the NAS. A cloud model needs a separate yes, because the extracted text then goes to that model's provider.
- It never moves, edits, renames or deletes original files, and every map is a new version.
- It never changes who can access anything. Someone without access is told why, and nothing else happens.
- Chaabi is an organiser, not legal or financial advice. It does not give anyone legal or financial authority.

## If something looks wrong

- **Chaabi asks for the full path of each folder:** NAS actions need absolute paths, such as /home/your-user/Papa Documents. Give the full path of every folder once, including the folder for the map.
- **The map says Money trail: not checked:** a bank statement could not be read, or was shared only as a photo. Add the statement as a PDF, then update the map with the owner.
- **The save is reported incomplete:** Chaabi shows the approved map in the chat so it can be copied, and never retries the save by itself. Ask it to save again.
- **No document photos were found:** photo indexing may not have finished. Chaabi then reports the photos as not searched, and never opens every photo instead.
- **An item says Not searched instead of Missing:** a search failed or could not read every file. Run "Check our readiness" again later.
- **A large folder takes a while:** documents are read in batches of up to 60 files.
