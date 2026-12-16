; Verify reserved desktop slots cannot activate a DE.
%include "syscalls.inc"
start:
    mov eax, SYS_GUI
    xor ebx, ebx
    int 0x80
    cmp eax, -1
    jne fail
    mov eax, SYS_SURFACE_CREATE
    int 0x80
    cmp eax, -1
    jne fail
    mov eax, SYS_NOTIFY
    int 0x80
    cmp eax, -1
    jne fail
    mov eax, SYS_FILE_OPEN_DLG
    int 0x80
    test eax, eax
    jne fail
    test ecx, ecx
    jne fail
    mov eax, SYS_FILE_SAVE_DLG
    int 0x80
    test eax, eax
    jne fail
    test ecx, ecx
    jne fail
    mov eax, SYS_PRINT
    mov ebx, ok
    int 0x80
    xor ebx, ebx
    jmp done
fail:
    mov eax, SYS_PRINT
    mov ebx, bad
    int 0x80
    mov ebx, 1
done:
    mov eax, SYS_EXIT
    int 0x80
ok db "SHELL_SCOPE_OK",10,0
bad db "SHELL_SCOPE_FAIL",10,0
