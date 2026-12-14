# Skill Hub listing

The values to use when publishing Chaabi on UGREEN Skill Hub (skills.ugreen.com/sg). An old publication request blocks the code `chaabi`, so on 11 Dec 2026 UGREEN asked for a new code, with `name:` in SKILL.md set to exactly that code. Chaabi is now published as `49518746/chaabi-family-map`.

| Field | Value |
|---|---|
| **Name** | `chaabi-family-map` |
| **Slug** | `chaabi-family-map` |
| **Icon** | `media/skill-icon.png` (512 × 512, a gold key on navy) |
| **Version** | 2.0.0 for the first listing under this code, then one step up for each update |
| **Package** | `dist/chaabi.zip`, built by `scripts/build_zip.py` (one top folder, `chaabi-family-map/`) |

The slug, the name and `name:` in `skill/chaabi-family-map/SKILL.md` are the same lowercase text. The kit fails a folder named differently from `name:`. On the test day, a Hub name that differed from `name:` failed the install with gRPC 10604, "Skill name does not match". UGREEN said the shown name may stay `chaabi`. We use the code for it too, to rule that error out. A test checks the name and the slug.

## Description

> When the person who knows where everything is can't tell you, Chaabi reads the papers, bank statements, photos and voice notes already on your NAS, and shows your family what exists, what's missing, and what to do.

## Release notes

> **Follow the money.** Chaabi now reads the bank statements already on the NAS and matches each premium, locker rent, investment and pension to the papers it found. A payment with no paper behind it becomes a Missing item, so a policy nobody knew about is found while the owner can still explain it. Shopping, bills, transfers to or from people and medical payments are never copied into the map.
>
> **Fixes from testing on the UGREEN NAS:**
> - The map is saved in one request and read back to confirm the save.
> - Nominee conflicts are checked across a policy and its change letters.
> - The owner is asked before any photo search wider than the shared folders.
> - Each voice note is transcribed in its own language.
> - Absolute folder paths are used throughout.
> - The chat stays short, so the local model does not repeat steps.

If the box has a short limit, use this line:

> Follow the money: bank-statement payments with no paper behind them become Missing items. Plus fixes from NAS testing: verified one-call save, nominee-conflict check, consent before wider photo search, per-note voice language.
