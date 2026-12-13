# Firmware 3.0.034.1

Original vendor file: `4-play_(GP)_3.0_034_1.hex`, unchanged.
Source: https://bliss-box.com/pages/downloads (3.0, compatible with LLAPI)
Archive: https://files.sellkite-media.com/u2uv6-4-play_gp_30_034_1.zip

SHA-256: `9b1069c149c2712a9e0aa020e58f7626224ff352f0e0df49b705a9a84d660a34`
Size: 80445 bytes. Intel HEX record checksums and EOF validated.
The USB product string is 4-PLAY(GP)PORT.1, also present in the previous firmware.
This does not establish hardware compatibility: physical BlisSTer validation is pending.
Firmware remains owned by Bliss-Box; it is not covered by the updater's GPL license.

The updater downloads this versioned file, checks both SHA-256 hashes, uses verified HTTPS,
and stops on failed downloads or flash errors. Run `bash blisSTer_updater.sh --check`
to check downloads without flashing. Use `--port 1`, `--port 2`, or `--port all` (default).
The port option prompts the user to hold the matching physical reset button; it does not
identify the port electronically. Hold only that reset button throughout each flash.
The installed firmware version is not read automatically.

Previous `latest.hex` (3.0.32.1) is preserved pending physical validation of the new version.
No firmware was flashed during script testing.

Updater improvements: UltimateMiSTer.com (RickDangerous).
Original updater copyright and GPL notice retained.
