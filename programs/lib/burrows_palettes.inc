; SPDX-FileCopyrightText: 2020-2026 Honey Badger Universe LLC
; SPDX-License-Identifier: GPL-3.0-only
; Twelve dwords in the existing Burrows theme ABI order.
; Contemporary Classic preserves the 15.2 neutral default.
%macro BURROWS_CLASSIC_PALETTE 0
        dd 0x00E4E8ED, 0x00F3F5F8, 0x00FFFFFF, 0x00F1F3F6
        dd 0x001D2430, 0x00FBFBFC, 0x00C3CAD3, 0x00FFFFFF
        dd 0x001D2430, 0x00E7EEF7, 0x00FFFFFF, 0x00336699
%endmacro

; Heritage palette from Mellivora v15.0.0, commit 1d2dfbe.
; Reuse only original palette values, not obsolete desktop implementation.
%macro BURROWS_HERITAGE_PALETTE 0
        dd 0x00008080, 0x00C0C0C0, 0x00000080, 0x00808080
        dd 0x00FFFFFF, 0x00C0C0C0, 0x00000000, 0x00C0C0C0
        dd 0x00000000, 0x00000080, 0x00C0C0C0, 0x00000080
%endmacro
