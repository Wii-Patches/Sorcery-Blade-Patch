"""Translations that live at fixed places in the main DOL.  (file offset, english) -- see dolstr.py."""
S = lambda *a: '\\n'.join(a)      # the game stores line breaks as a literal backslash-n
DOL = [
 (0x227e90, S("The WiiWare system files are corrupted.", "Please delete the WiiWare in the Channel", "Management screen, then download it again", "from the Wii Shop Channel.", "If this message still appears, please", "contact Nintendo Customer Support."), 271),
 (0x227f9f, S("Saving.", "Do not touch the POWER Button", "or the RESET Button."), 271),
 (0x2280ae, S("There is not enough free space in the", "Wii System Memory.", "In the Data Management screen, move data", "to an SD Card or delete data to free up", "<X> blocks."), 271),
 (0x2281bd, S("There are not enough free files in the", "Wii System Memory.", "In the Data Management screen, move data", "to an SD Card or delete data."), 271),
 (0x2282cc, S("The free space in the Wii System Memory", "is abnormal.", "Please read the Wii Operations Manual", "for details."), 271),
 (0x2283db, S("The number of free files in the Wii System", "Memory is abnormal.", "Please read the Wii Operations Manual", "for details."), 271),
 (0x2284ea, S("The data is corrupted,", "so this file cannot be used."), 271),
 (0x2285f9, S("The Wii System Memory is corrupted.", "Please read the Wii Operations Manual", "for details."), 271),
 (0x228708, S("Saving. Do not touch the POWER Button", "or the RESET Button."), 271),
 (0x228817, S("To organize the contents of the", "Wii System Memory, use the Wii Data", "Management screen."), 271),
 (0x228926, S("Could not write to or read from the", "Wii System Memory.", "Please read the Wii Operations Manual", "for details."), 271),
 (0x228a35, "Checking the Wii System Memory.", 271),
 (0x228b44, "Deleting the file.", 271),
 (0x228c53, "Deleted the corrupted file.", 271),
 (0x228d62, S("Create a save file for this", "application?"), 271),
 (0x228e71, "Creating the file.", 271),
 (0x228f80, S("If you start this way, you won't be", "able to save. Is that OK?"), 271),
 (0x22908f, S("An error occurred while writing to or", "reading from the Wii System Memory.", "Please read the Wii Operations Manual", "for details."), 271),
 (0x2294cb, "No", 271),
 (0x2295da, "Delete the file", 271),
 (0x2296e9, "Continue without saving/loading", 271),
 (0x2297f8, "Start without saving", 271),
 (0x229907, "Return to the Wii Menu", 271),
 (0x229a16, "Loading data", 271),
 (0x229c71, "Wii Remote"),
 (0x22f5df, "[1] + [2] Reload data"),
 (0x235a8f, "<WiiWare>"),
 (0x235a9d, "Sorcery Blade"),
]
# save-data banner (UTF-16BE title, subtitle) -- see Dol.banner
DOL_BANNER = (0x2448b0, "Sorcery Blade", "SF Fantasy RPG")
