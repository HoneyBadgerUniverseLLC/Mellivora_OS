; Named credential store shell interface; experimental volume crypt is
; preserved under Experiment/Encryption, not enabled in standard 16.0.0.
HBFS_FEAT_CRYPT equ (1 << 2)
HBFS_SB_CRYPT equ 96
msg_hbfs_crypt_retired: db "HBFS: encrypted volume refused; not mounted", 0x0A, 0
msg_crypt_no_key: db "key: no such key in the store", 0x0A, 0

;-----------------------------------------------------------------------
; crypt_next_token - take the next word from the command line
;   In : ESI = source, EDX = destination size in characters
;        (the source is advanced past the word)
;   Out: EDI = destination, ESI advanced, CF set when there is no word
;-----------------------------------------------------------------------
crypt_next_token:
        push eax
        push ecx
        push edi
        call skip_spaces
        cmp byte [esi], 0
        je .cnt_none
        mov ecx, edx
        test ecx, ecx
        jz .cnt_none
.cnt_copy:
        mov al, [esi]
        test al, al
        jz .cnt_end
        cmp al, ' '
        je .cnt_end
        mov [edi], al
        inc esi
        inc edi
        dec ecx
        jnz .cnt_copy
.cnt_end:
        mov byte [edi], 0
        pop edi
        pop ecx
        pop eax
        clc
        ret
.cnt_none:
        pop edi
        pop ecx
        pop eax
        stc
        ret

;-----------------------------------------------------------------------
; key_command - `key add <name> <hex>`, `key list`, `key del <name>`
;-----------------------------------------------------------------------
key_command:
        pushad
        cmp byte [esi], 0
        je .kc_usage
        mov esi, line_buffer
        mov edi, cmd_key_str
        call str_starts_with           ; ESI past the command word

        mov edi, tok_buf
        mov edx, 32
        call crypt_next_token
        jc .kc_usage

        ; add?
        mov esi, tok_buf
        mov edi, word_add
        call crypt_token_is
        jc .kc_add
        mov esi, tok_buf
        mov edi, word_list
        call crypt_token_is
        jc .kc_list
        mov esi, tok_buf
        mov edi, word_del
        call crypt_token_is
        jc .kc_del
        jmp .kc_usage

.kc_add:
        ; A volume key unlocks or encrypts the disk, so only root may manage
        ; the store. `key list` stays open: it shows names and lengths, never
        ; the secret itself.
        call obj_identity
        test eax, eax
        jnz .kc_denied
        ; The remainder of the line is the name, then the hex.
        mov esi, line_buffer
        mov edi, cmd_key_str
        call str_starts_with
        mov edi, tok_buf               ; skip "add"
        mov edx, 32
        call crypt_next_token
        mov edi, name_buf2
        mov edx, 32
        call crypt_next_token
        jc .kc_usage
        mov edi, hex_buf
        mov edx, 72                    ; 64 digits, and room to see an extra
        call crypt_next_token
        jc .kc_usage
        mov esi, name_buf2
        mov edi, hex_buf
        call key_add
        jc .kc_add_fail
        mov esi, msg_key_added
        call vga_print
        jmp .kc_done
.kc_add_fail:
        mov esi, msg_key_add_fail
        call vga_print
        jmp .kc_done

.kc_del:
        call obj_identity
        test eax, eax
        jnz .kc_denied
        mov esi, line_buffer
        mov edi, cmd_key_str
        call str_starts_with
        mov edi, tok_buf
        mov edx, 32
        call crypt_next_token
        mov edi, name_buf2
        mov edx, 32
        call crypt_next_token
        jc .kc_usage
        mov esi, name_buf2
        call key_del
        jc .kc_no_such
        mov esi, msg_key_deleted
        call vga_print
        jmp .kc_done

.kc_list:
        call key_list
        jmp .kc_done

.kc_no_such:
        mov esi, msg_crypt_no_key
        call vga_print
        jmp .kc_done
.kc_denied:
        mov esi, msg_key_denied
        call vga_print
        jmp .kc_done
.kc_usage:
        mov esi, msg_key_usage
        call vga_print
.kc_done:
        popad
        ret

; ZF-style token compare: CF set when the null-terminated strings match
crypt_token_is:
        push esi
        push edi
.cti_loop:
        mov al, [esi]
        cmp al, [edi]
        jne .cti_no
        test al, al
        jz .cti_yes
        inc esi
        inc edi
        jmp .cti_loop
.cti_yes:
        pop edi
        pop esi
        stc
        ret
.cti_no:
        pop edi
        pop esi
        clc
        ret

;-----------------------------------------------------------------------
; key_list - names and lengths, never the secret
;-----------------------------------------------------------------------
key_list:
        pushad
        mov esi, msg_key_head
        call vga_print
        xor ecx, ecx
.kl_loop:
        cmp ecx, KEY_SLOTS
        jae .kl_done
        cmp byte [key_used + ecx], 0
        je .kl_next
        push ecx
        mov eax, ecx
        call key_slot_of
        mov esi, ebx
        call vga_print
        mov esi, msg_key_len
        call vga_print
        mov eax, KEY_SECRET_BYTES
        call vga_print_dec
        mov esi, msg_key_bytes
        call vga_print
        pop ecx
.kl_next:
        inc ecx
        jmp .kl_loop
.kl_done:
        cmp dword [key_count], 0
        jne .kl_out
        mov esi, msg_key_empty
        call vga_print
.kl_out:
        popad
        ret

crypt_command:
        pushad
        mov esi, msg_crypt_retired
        call vga_print
        popad
        ret
msg_crypt_retired: db "crypt: retired from standard 16.0.0", 0x0A, 0

word_add:      db "add", 0
word_list:     db "list", 0
word_del:      db "del", 0
msg_key_head:        db 0x0A, "Keys in the store:", 0x0A, 0
msg_key_empty:       db "  (none)", 0x0A, 0
msg_key_len:         db "  ", 0
msg_key_bytes:       db " bytes", 0x0A, 0
msg_key_added:       db "key: stored", 0x0A, 0
msg_key_denied:      db "key: permission denied", 0x0A, 0
msg_key_add_fail:    db "key: refused (duplicate name, bad name or not 64 hex digits)", 0x0A, 0
msg_key_deleted:     db "key: deleted", 0x0A, 0
msg_key_usage:       db "key add <name> <64 hex> | key list | key del <name>", 0x0A, 0
cmd_key_str:    db "key", 0
cmd_crypt_str:  db "crypt", 0

align 4
tok_buf:    times 32 db 0
name_buf2:  times 32 db 0
hex_buf:    times 80 db 0
