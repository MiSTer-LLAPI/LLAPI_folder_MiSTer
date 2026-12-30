# Firmware companion sources and licenses

The shared helper, installer and tests are adapted from
`MiSTer-LLAPI/blisSTer_flash` commit
`dc186e4a736ef28dc7af6c59814260fc1d6555ed`. The original files and complete
repository source are preserved in `reference/upstream-source.tar.gz`.
`PROVENANCE.json` records that archive's checksum and the original checksum of
each copied file. Integration changes add exact Controller Lab core identity,
shared-service handoff, package paths, and corresponding tests.

The helper and installation code retain GPL-3.0-or-later licensing and their
original copyright notices. See `LICENSE` and `reference/NOTICE.md`.

The unchanged historical ARM `package/blisSTer_flash` executable retains the
upstream license in `reference/UPSTREAM_LICENSE.txt`; its corresponding
`commandline/` sources are inside the original source archive. This integration
does not claim to have rebuilt or reproduced that historical executable.

The unchanged `package/3.0.034.1.hex` firmware remains owned by Bliss-Box and is
not covered by the helper's GPL license. Its original vendor provenance and
validation limits are preserved in `reference/FIRMWARE-3.0.034.1.md`.

No physical firmware flash was performed during development or tests. Package
hash validation, FPGA compilation and simulation do not establish physical
adapter compatibility or firmware read-back verification.
