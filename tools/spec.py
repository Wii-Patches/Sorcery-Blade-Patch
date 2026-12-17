"""Translations that live at fixed places in the main DOL.  (file offset, english) -- see dolstr.py."""

S = lambda *a: "\\n".join(a)  # the game stores line breaks as a literal backslash-n
DOL = [
    (
        0x227E90,
        S(
            "The WiiWare system files are corrupted.",
            "Please delete the WiiWare in the Channel",
            "Management screen, then download it again",
            "from the Wii Shop Channel.",
            "If this message still appears, please",
            "contact Nintendo Customer Support.",
        ),
        271,
    ),
    (0x227F9F, S("Saving.", "Do not touch the POWER Button", "or the RESET Button."), 271),
    (
        0x2280AE,
        S(
            "There is not enough free space in the",
            "Wii System Memory.",
            "In the Data Management screen, move data",
            "to an SD Card or delete data to free up",
            "<X> blocks.",
        ),
        271,
    ),
    (
        0x2281BD,
        S(
            "There are not enough free files in the",
            "Wii System Memory.",
            "In the Data Management screen, move data",
            "to an SD Card or delete data.",
        ),
        271,
    ),
    (
        0x2282CC,
        S(
            "The free space in the Wii System Memory",
            "is abnormal.",
            "Please read the Wii Operations Manual",
            "for details.",
        ),
        271,
    ),
    (
        0x2283DB,
        S(
            "The number of free files in the Wii System",
            "Memory is abnormal.",
            "Please read the Wii Operations Manual",
            "for details.",
        ),
        271,
    ),
    (0x2284EA, S("The data is corrupted,", "so this file cannot be used."), 271),
    (0x2285F9, S("The Wii System Memory is corrupted.", "Please read the Wii Operations Manual", "for details."), 271),
    (0x228708, S("Saving. Do not touch the POWER Button", "or the RESET Button."), 271),
    (0x228817, S("To organize the contents of the", "Wii System Memory, use the Wii Data", "Management screen."), 271),
    (
        0x228926,
        S(
            "Could not write to or read from the",
            "Wii System Memory.",
            "Please read the Wii Operations Manual",
            "for details.",
        ),
        271,
    ),
    (0x228A35, "Checking the Wii System Memory.", 271),
    (0x228B44, "Deleting the file.", 271),
    (0x228C53, "Deleted the corrupted file.", 271),
    (0x228D62, S("Create a save file for this", "application?"), 271),
    (0x228E71, "Creating the file.", 271),
    (0x228F80, S("If you start this way, you won't be", "able to save. Is that OK?"), 271),
    (
        0x22908F,
        S(
            "An error occurred while writing to or",
            "reading from the Wii System Memory.",
            "Please read the Wii Operations Manual",
            "for details.",
        ),
        271,
    ),
    (0x2294CB, "No", 271),
    (0x2295DA, "Delete the file", 271),
    (0x2296E9, "Continue without saving/loading", 271),
    (0x2297F8, "Start without saving", 271),
    (0x229907, "Return to the Wii Menu", 271),
    (0x229A16, "Loading data", 271),
    (0x229C71, "Wii Remote"),
    (0x22F5DF, "[1] + [2] Reload data"),
    (0x235A8F, "<WiiWare>"),
    (0x235A9D, "Sorcery Blade"),
]
# save-data banner (UTF-16BE title, subtitle) -- see Dol.banner
DOL_BANNER = (0x2448B0, "Sorcery Blade", "SF Fantasy RPG")
