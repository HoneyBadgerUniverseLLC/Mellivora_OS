; Regression for exhausted task slots after joined or detached thread exits.
; One process creates >MAX_TASKS (128) threads, one at a time. A delayed
; worker makes the immediate join block rather than collect an existing zombie.
; "d" runs the detached control separately, with a known shared stack.
%include "syscalls.inc"
%include "lib/obj.inc"

ROUNDS equ 160
STATUS equ 37

start:
        mov eax, SYS_GETARGS
        mov ebx, args
        int 0x80
        mov esi, args
.skip:  cmp byte [esi], ' '
        jne .mode
        inc esi
        jmp .skip
.mode:  cmp byte [esi], 'd'
        sete byte [detached]

.loop:
        mov dword [done], 0
        mov eax, SYS_CLONE
        mov ebx, worker
        mov ecx, worker_stack_end - 16
        xor edx, edx
        int 0x80
        test eax, eax
        jle fail_create
        mov [tid], eax
        cmp byte [detached], 0
        jne .detach

        mov eax, SYS_WAITPID
        mov ebx, [tid]
        int 0x80
        cmp eax, STATUS
        jne fail_join
        jmp .next

.detach:
        mov eax, SYS_THREAD_DETACH
        mov ebx, [tid]
        int 0x80
        test eax, eax
        jnz fail_detach
        ; A detached worker terminates after two ticks, with no other
        ; peer. Sleep long enough to let it retire before reusing its stack.
        mov eax, SYS_SLEEP
        mov ebx, 8
        int 0x80
        cmp dword [done], 1
        jne fail_detach

.next:
        inc dword [round]
        cmp dword [round], ROUNDS
        jb .loop
        mov ebx, join_ok
        cmp byte [detached], 0
        je .report
        mov ebx, detach_ok
.report:
        mov eax, SYS_SERIAL
        int 0x80
        xor ebx, ebx
        mov eax, SYS_EXIT
        int 0x80

worker:
        mov eax, SYS_SLEEP
        mov ebx, 2
        int 0x80
        mov dword [done], 1
        mov eax, SYS_THREAD_EXIT
        mov ebx, STATUS
        int 0x80
        ud2

fail_create:
        mov ebx, create_bad
        jmp fail
fail_join:
        mov ebx, join_bad
        jmp fail
fail_detach:
        mov ebx, detach_bad
fail:
        mov eax, SYS_SERIAL
        int 0x80
        ; Print iteration as eight hex digits to the VGA console.
        mov eax, [round]
        call obj_hex
        call obj_nl
        mov ebx, 1
        mov eax, SYS_EXIT
        int 0x80

join_ok: db "THREAD_REAP_JOIN_OK", 10, 0
detach_ok: db "THREAD_REAP_DETACH_OK", 10, 0
create_bad: db "THREAD_REAP_FAIL_CREATE", 10, 0
join_bad: db "THREAD_REAP_FAIL_JOIN", 10, 0
detach_bad: db "THREAD_REAP_FAIL_DETACH", 10, 0
round: dd 0
tid: dd 0
done: dd 0
detached: db 0
args: times 512 db 0
align 16, db 0
worker_stack: times 4096 db 0
worker_stack_end:
