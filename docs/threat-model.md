# Threat model

What Chaabi protects, who could misuse it, how each risk is bounded, and what remains. For how each rule maps to UGREEN's guidelines, see [`rules-audit.md`](rules-audit.md).

## What is sensitive

The Family Map is an index of a family's money and papers: items, institutions, masked references, nominees, contacts, deadlines, and where the paper originals are kept. No single fact in it is new, since every fact comes from files already on the NAS. The risk is the **aggregation**: one file tells a reader what exists and where to find it.

## Trust boundary

- **The NAS is the boundary.** Chaabi runs with the access of the person using it. It never grants, changes or works around access, and a person without access is told why and nothing else happens.
- **UGOS enforces permissions; Chaabi minimises.** The Skill's privacy rules are instructions to UGREEN's own agents. Folder permissions are enforced by the NAS, not by the Skill. Chaabi adds consent, minimum reading and masking on top.

## Threats and how they are bounded

| Who or what | Risk | How it is bounded | What remains |
|---|---|---|---|
| A family member who should not see everything, such as an estranged spouse or a relative in a dispute | Reads the map and learns what exists | The owner chooses a **Private Map** (only the owner's folder) or a **Family Continuity Map**, and confirms who can already read that folder. Chaabi never shares, emails or uploads anything. | Anyone the NAS lets read that folder can read the whole map. There are no per-person views inside one file. |
| Pressure on an elderly or unwell owner | Setup run against the owner's wishes | Consent must come from the owner, present in the conversation. A cloud model needs a second, separate yes. | Chaabi cannot detect coercion. |
| Someone without access | Asks Chaabi to fetch the map another way | Chaabi explains and stops. It never looks for a workaround (rehearsal S3). | None. |
| A permitted member running "What if…" to plan a claim | Learns the asset list | Only possible with access they already have. Every plan says it gives no legal or financial authority, and a nominee is not treated as the owner. | Chaabi keeps no log of who asked. The NAS's own access logs are the audit trail. |
| Over-collection | Personal photos or ID numbers read | Only photos whose indexed text matches a document term are opened. A photo matching only an identity term is recorded by location and never opened. Identifiers are masked to the last 4 characters, and passwords, PINs and OTPs are never copied. | The location of an ID image is recorded. Masked digits plus a name can still identify someone to a person who already knows them. |
| A cloud model | Extracted text leaves the NAS | The local model is recommended. A cloud model, or "not sure", needs a separate explicit yes after Chaabi explains what would be sent. | Chaabi cannot verify where the model runs. |
| Instructions hidden inside a document | A file tries to change what Chaabi does | Delegations are fixed instructions. Only real results pass downstream, and every fact must carry its source. | The agents are language models, so this risk is reduced, not removed. |
| A misread document | Wrong conclusions in a hard moment | Every fact is labelled. Missing needs a search that read every file in full, and a failed search says Not searched. The map never says who inherits. Chaabi is not legal or financial advice. | Extraction can still be wrong, so the family checks the original document before acting. |
| A stale map | Decisions on old facts | Every map, report and card shows "Map last updated". The readiness check recalculates dates and reports changed files. | A card is a snapshot until a new one is saved. |
| The optional family viewer | Snooping or password guessing on the home network | A password of 12 or more characters, a lockout after 20 wrong tries a minute, read-only, bound to the NAS's LAN address, no outside requests. | Plain HTTP: anyone on the same Wi-Fi could read it. Use a trusted network or an HTTPS reverse proxy. |

## Withdrawing

The owner can withdraw at any time:
1. Delete the `Family-Map…` and `Emergency-Card…` files, and the Family Papers album.
2. Change the folder permissions, and stop the family viewer.

Chaabi keeps no other copy: transcripts are not saved to the NAS, and plans and reports are saved only when someone asks.

## What Chaabi does not do

- It has no audit log of its own.
- It has no per-person access levels inside one map.
- It adds no encryption beyond what the NAS provides.
- It cannot verify that a document is genuine, or that the person at the keyboard is who they say they are.
