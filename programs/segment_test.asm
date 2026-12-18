; Verify flat selectors across a real ring-3 launch and kernel reentry.
%include "syscalls.inc"
start:
        xor eax,eax
        mov ax,ds
        cmp ax,0x23
        jne fail
        mov ax,es
        cmp ax,0x23
        jne fail
        ; Null selectors are legal to load but not to dereference. INT must
        ; normalize the kernel's flat data segment before any memory access.
        xor eax,eax
        mov ds,ax
        mov es,ax
        mov fs,ax
        mov gs,ax
        std
        mov eax,SYS_GETTIME
        int 0x80
        cld
        mov ax,ds
        cmp ax,0x23
        jne fail
        mov ax,es
        cmp ax,0x23
        jne fail
        mov eax,SYS_PRINT
        mov ebx,passed
        int 0x80
        xor ebx,ebx
        jmp done
fail:
        mov eax,SYS_PRINT
        mov ebx,failed
        int 0x80
        mov ebx,1
done:
        mov eax,SYS_EXIT
        int 0x80
passed db "SEGMENT_OK",10,0
failed db "SEGMENT_FAIL",10,0
