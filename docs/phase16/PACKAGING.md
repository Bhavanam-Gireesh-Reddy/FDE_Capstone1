# Backup and final ZIP

## 1. Back up the evidence

**Current state (23 December 2026):** the backup in `submission/phase14c/ticketsense_cache/original_backup/` matches the original saved answers and usage records byte for byte. **It is on the same computer. No copy on another device has been verified.**

**Do this soon.** The originals are in Windows' temporary folder, which a cleanup can empty. If the laptop fails, both copies are lost. The live answers cannot be recreated exactly.

The manifest `EVIDENCE_MANIFEST.json` lists the hashes of 187 files. Only names, sizes and hashes are recorded.

**Copy to an external drive.** Run these from the project folder. Change `E:` if your drive uses another letter.

```powershell
robocopy . "E:\TicketSense_Backup" /E /XD .FDE_Capstone node_modules .next .browser-profile .npm-cache __pycache__ /XF .env .env.local
```

Robocopy finishes with code 1 when it has copied files. That is success. The copy is about 19 MB.

**Check the copy:**

```powershell
.\.FDE_Capstone\Scripts\python.exe -B docs\phase16\evidence_manifest.py --check "E:\TicketSense_Backup"
```

You should see `187 of 187 files match`. If the total changed because files were updated, run the command without `--check` to rebuild the list, then copy again.

- **Private cloud:** copy the same folder to a private location, with sharing turned off. Then download it to a new folder and run the check on that folder. The copy includes course files and saved model answers, so never use a shared or public folder.
- **Your API key** is left out on purpose. Keep it in a password manager, or create a new one later.

I tested the copy and the check using a temporary folder on this computer.

## 2. Build the final ZIP

**Done on 23 December 2026,** after you approved the [written answers](WRITTEN_ANSWERS_REVIEW.md). Rebuilt the same day with the author name Gireesh Reddy Bhavanam.

ZIP hash (SHA-256): `c06f20c9533ca969183c8b3cd12c1a0c2acb8983bde47dc67f5dd930ccb10911`

Build it again only if you change one of the three files:

1. Move the existing ZIP out of `submission/`.
2. Check the folder without writing anything:

   ```powershell
   .\.FDE_Capstone\Scripts\python.exe -B docs\phase16\build_submission_zip.py
   ```

3. When it says `READY`, build the ZIP:

   ```powershell
   .\.FDE_Capstone\Scripts\python.exe -B docs\phase16\build_submission_zip.py --write
   ```

The file is `submission/TicketSense_Final_Submission_Gireesh_Reddy_Bhavanam.zip`, containing only the notebook, `README.md` and `requirements.txt`.

**Do not upload `submission/TicketSense_submission.zip`.** It is an older package, from before the final notebook.

The script stops if any of these fail: the exact file list, the ZIP's integrity, notebook validity, saved errors, live calls off, your name, the main results in the README, keys or personal paths, and the notebook's match with the recorded evidence. **All of them passed for this ZIP.**

## 3. Submit

You upload the ZIP to the LMS yourself. Aim for 29 December 2026. The deadline is 30 December. Check the exact time and time zone in the LMS, download the uploaded file again, and keep the receipt.
