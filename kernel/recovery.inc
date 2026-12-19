; First-stage fatal fault reporting. No allocator, filesystem or scheduler
; calls: an unrecoverable supervisor fault may have occurred inside any of them.
; This is a serial context record, not yet a persistent memory dump.
; In: EAX=EIP, EBX=CS, ECX=error (0 if none), EDX=CR2 (0 unless page fault),
;     ESI=kind string. Does not return.
recovery_fatal_stop:
        cli
        cld
        pushad
        mov ebp, esp
        mov esi, recovery_header
        call recovery_print
        mov esi, [ebp + 4]
        call recovery_print
        mov esi, recovery_eip
        call recovery_print
        mov eax, [ebp + 28]
        call recovery_hex
        mov esi, recovery_cs
        call recovery_print
        mov eax, [ebp + 16]
        call recovery_hex
        mov esi, recovery_error
        call recovery_print
        mov eax, [ebp + 24]
        call recovery_hex
        mov esi, recovery_address
        call recovery_print
        mov eax, [ebp + 20]
        call recovery_hex
        mov esi, recovery_end
        call recovery_print
        ; In text mode, a direct VGA message avoids the regular console's
        ; locks, redraw and serial mirroring. Do not touch graphics mappings.
        cmp byte [vbe_active], 0
        jne .halt
        mov edi, 0xB8000
        mov esi, recovery_screen
        mov ah, 0x4F
.screen:
        lodsb
        test al, al
        jz .halt
        stosw
        jmp .screen
.halt:
        cli
        hlt
        jmp .halt

; Bounded UART poll: a missing/wedged COM1 cannot prevent the halt.
; Preserves GPRs. Does not acquire a lock or assume the normal console works.
recovery_putc:
        cmp byte [serial_present], 0
        je .skip
        push eax
        push ecx
        push edx
        mov ah, al
        mov ecx, 65536
.wait:
        mov dx, COM1_LSR
        in al, dx
        test al, 0x20
        jnz .send
        loop .wait
        jmp .done
.send:
        mov al, ah
        mov dx, COM1_PORT
        out dx, al
.done:
        pop edx
        pop ecx
        pop eax
.skip:
        ret

recovery_print:
        lodsb
        test al, al
        jz .done
        call recovery_putc
        jmp recovery_print
.done:
        ret

recovery_hex:
        mov ecx, 8
.next:
        rol eax, 4
        push eax
        and al, 15
        cmp al, 10
        jb .digit
        add al, 'A' - 10
        jmp .out
.digit:
        add al, '0'
.out:
        call recovery_putc
        pop eax
        loop .next
        ret

recovery_header:     db 10, "KERNEL PANIC RECOVERY_V1 kind=", 0
recovery_kind_noerr: db "exception-noerr", 0
recovery_kind_err:   db "exception-err", 0
recovery_kind_page:  db "page", 0
recovery_eip:        db " eip=", 0
recovery_cs:         db " cs=", 0
recovery_error:      db " error=", 0
recovery_address:    db " address=", 0
recovery_end:        db 10, 0
recovery_screen:     db "KERNEL PANIC - halted; capture COM1 diagnostic and reboot.", 0
