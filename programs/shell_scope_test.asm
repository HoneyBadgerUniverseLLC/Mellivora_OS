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
    ; 640x480, 800x600, 1024x768 standalone VBE modes.
    mov ecx, 640
    mov edx, 480
    call check_mode
    mov ecx, 800
    mov edx, 600
    call check_mode
    mov ecx, 1024
    mov edx, 768
    call check_mode
    ; Intentionally exit with graphics active; the shell must restore text.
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
check_mode:
    mov [width], ecx
    mov [height], edx
    mov eax, SYS_FRAMEBUF
    mov ebx, 1
    mov esi, 32
    int 0x80
    cmp eax, -1
    je fail
    mov eax, SYS_FRAMEBUF
    xor ebx, ebx
    int 0x80
    test eax, eax
    jz fail
    cmp ebx, [width]
    jne fail
    cmp ecx, [height]
    jne fail
    cmp edx, 32
    jne fail
    mov dword [eax], 0x00FFFFFF
    mov eax, SYS_FRAMEBUF
    mov ebx, 3
    xor ecx, ecx
    xor edx, edx
    mov esi, graphic_text
    mov edi, 0x00FFFFFF
    int 0x80
    mov eax, SYS_FRAMEBUF
    mov ebx, 4
    int 0x80
    ; Explicit restoration before checking the next mode is exercised too.
    cmp dword [width], 1024
    je .done
    mov eax, SYS_FRAMEBUF
    mov ebx, 2
    int 0x80
.done:
    ret
width dd 0
height dd 0
graphic_text db "Mellivora graphics",0
ok db "SHELL_SCOPE_OK",10,0
bad db "SHELL_SCOPE_FAIL",10,0
