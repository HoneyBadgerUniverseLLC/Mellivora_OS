# HBFS volume encryption experiment

Retired from the standard Mellivora/OS 16.0.0 release scope by maintainer decision on 2026-12-18. Candidate research for Mellivora Deluxe, not part of the standard boot image or release qualification.

This archive preserves the AES-256-XTS volume implementation, AES source, strengthened guest test and reintegration patch against base commit d6d60889daf72229e71bef3748069f4e3ae0c5ad. The patch includes the HBFS mount, label and snapshot safeguards and initialization of the fixed encryption-region geometry. Apply only in a separate research checkout after reviewing current format and cache interfaces. The archived test expects its original source-tree location; it is not a standard release test.

The focused diagnostic build and encryption gate exited 0 on the Mac Studio; see evidence/crypt-gate.log. This is not full release qualification. In particular, encrypted v3 snapshot mutation was explicitly refused because of legacy layout overlap. Future work must resolve the on-disk layout, review migration, test recovery and qualify encryption on Deluxe hardware. Preserve the older published OS and original encrypted images for recovery; never format an encrypted volume to open it.
