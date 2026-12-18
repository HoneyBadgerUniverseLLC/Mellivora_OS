; SYS_WAITPID promises -1 for an invalid PID. Do not leave the
; foreground task asleep forever waiting for a death that cannot occur.
%include "syscalls.inc"

start:
        mov eax, SYS_SERIAL
        mov ebx, begin_msg
        int 0x80

        mov ebx, 0
        call expect_error
        mov ebx, 9999
        call expect_error
        mov eax, SYS_GETPID
        int 0x80
        mov ebx, eax
        call expect_error

        mov eax, SYS_FORK
        int 0x80
        test eax, eax
        js fail
        jz child
        mov [pid], eax
        mov ebx, eax
        mov eax, SYS_WAITPID
        int 0x80
        cmp eax, 47
        jne fail
        mov ebx, [pid]
        call expect_error

        mov eax, SYS_SERIAL
        mov ebx, ok_msg
        int 0x80
        mov eax, SYS_EXIT
        xor ebx, ebx
        int 0x80

expect_error:
        mov eax, SYS_WAITPID
        int 0x80
        cmp eax, -1
        jne fail
        ret
child:
        mov ebx, 47
        mov eax, SYS_EXIT
        int 0x80
fail:
        mov eax, SYS_SERIAL
        mov ebx, fail_msg
        int 0x80
        mov eax, SYS_EXIT
        mov ebx, 1
        int 0x80

begin_msg: db "WAITPID_INVALID_BEGIN", 10, 0
ok_msg: db "WAITPID_INVALID_OK", 10, 0
fail_msg: db "WAITPID_INVALID_FAIL", 10, 0
pid: dd 0
