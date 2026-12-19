; mix.asm - WAV Audio Mixer (v9.0)
; Mixes two WAV files and plays via sys_audio_write_chan.
; Usage: mix <file1.wav> <file2.wav>
; Both files must be 44100 Hz, 16-bit, stereo PCM.

%include "syscalls.inc"

WAV_HDR_SIZE equ 44
MIX_BUF_SIZE equ 65536       ; 64 KB mix chunk

start:
        mov eax, SYS_GETARGS
        mov ebx, arg_buf
        int 0x80

        mov esi, arg_buf
        call skip_spaces
        cmp byte [esi], 0
        je .usage

        ; Parse file1
        mov edi, fname1
        call copy_token
        call skip_spaces
        cmp byte [esi], 0
        je .usage

        ; Parse file2
        mov edi, fname2
        call copy_token

        ; Bound both reads and accept canonical 44-byte stereo PCM headers.
        mov ebx, fname1
        mov edi, buf1
        call read_wave
        jc .open_fail
        mov [len1], eax
        mov ebx, fname2
        mov edi, buf2
        call read_wave
        jc .open_fail
        mov [len2], eax

        ; Mix: for each 16-bit sample pair, add and clamp
        ; Skip WAV headers
        mov esi, buf1 + WAV_HDR_SIZE
        mov edi, buf2 + WAV_HDR_SIZE
        mov ecx, [len1]
        sub ecx, WAV_HDR_SIZE
        push ecx
        mov ecx, [len2]
        sub ecx, WAV_HDR_SIZE
        pop ebx
        cmp ecx, ebx
        jle .use_len2
        mov ecx, ebx           ; use min(len1,len2)
.use_len2:
        ; ecx = number of bytes to mix (samples * 2 bytes each)
        shr ecx, 1             ; pairs of bytes → 16-bit samples
        mov [mix_samples], ecx

        xor ebx, ebx           ; sample index
.mix_loop:
        cmp ebx, [mix_samples]
        jge .mix_done
        ; Load 16-bit signed sample from each buffer
        movsx eax, word [esi + ebx*2]
        movsx edx, word [edi + ebx*2]
        add eax, edx
        ; Clamp to [-32768, 32767]
        cmp eax, 32767
        jle .clamp_lo
        mov eax, 32767
        jmp .store_sample
.clamp_lo:
        cmp eax, -32768
        jge .store_sample
        mov eax, -32768
.store_sample:
        mov [mix_out + ebx*2], ax
        inc ebx
        jmp .mix_loop
.mix_done:

        mov eax, SYS_AUDIO_STATUS
        int 0x80
        test ebx, ebx
        jz .ac97
        mov eax, SYS_AUDIO_PLAY
        mov ebx, mix_out
        mov ecx, [mix_samples]
        shl ecx, 1
        mov edx, 44100 | (7 << 16)
        int 0x80
        test eax, eax
        jnz .no_audio
        jmp .played
.ac97:
        mov eax, SYS_AUDIO_OPEN
        int 0x80
        test eax, eax
        js .no_audio
        mov [chan_id], eax
        mov ebx, eax
        mov eax, SYS_AUDIO_WRITE
        mov ecx, mix_out
        mov edx, [mix_samples]
        shl edx, 1
        int 0x80
        push eax
        mov eax, SYS_AUDIO_CLOSE_CHAN
        mov ebx, [chan_id]
        int 0x80
        pop eax
        test eax, eax
        jle .no_audio
.played:
        ; Done
        mov eax, SYS_PRINT
        mov ebx, msg_done
        int 0x80
        jmp .exit

.no_audio:
        mov eax, SYS_PRINT
        mov ebx, msg_no_audio
        int 0x80
        jmp .exit

.open_fail:
        mov eax, SYS_PRINT
        mov ebx, msg_open_fail
        int 0x80
        jmp .exit

.usage:
        mov eax, SYS_PRINT
        mov ebx, msg_usage
        int 0x80

.exit:
        mov eax, SYS_EXIT
        xor ebx, ebx
        int 0x80

;---------------------------------------
; Read a short clip without relying on whole-file reads.
read_wave:
        push edi
        xor ecx, ecx
        mov eax, SYS_OPEN
        int 0x80
        pop edi
        test eax, eax
        js .bad
        push edi
        mov [fd], eax
        mov [dest], edi
        mov dword [used], 0
.read:
        mov ebx, [fd]
        mov ecx, [dest]
        add ecx, [used]
        mov edx, WAV_HDR_SIZE + MIX_BUF_SIZE
        sub edx, [used]
        jz .close
        mov eax, SYS_READ
        int 0x80
        test eax, eax
        jz .close
        js .failed
        add [used], eax
        jmp .read
.failed:
        mov dword [used], 0
.close:
        mov ebx, [fd]
        push dword [used]
        mov eax, SYS_CLOSE
        int 0x80
        pop eax
        pop edi
        cmp eax, WAV_HDR_SIZE + 4
        jl .bad
        cmp dword [edi], 'RIFF'
        jne .bad
        cmp dword [edi+8], 'WAVE'
        jne .bad
        cmp dword [edi+12], 'fmt '
        jne .bad
        cmp dword [edi+16], 16
        jne .bad
        cmp dword [edi+20], 0x20001
        jne .bad
        cmp dword [edi+24], 44100
        jne .bad
        cmp dword [edi+32], 0x100004
        jne .bad
        cmp dword [edi+36], 'data'
        jne .bad
        sub eax, WAV_HDR_SIZE
        cmp eax, [edi+40]
        jne .bad
        test eax, 3
        jnz .bad
        add eax, WAV_HDR_SIZE
        clc
        ret
.bad:
        stc
        ret

; copy_token: copy word from ESI to EDI (up to space/null)
;---------------------------------------
copy_token:
        push ecx
        mov ecx, 127
.ct_loop:
        lodsb
        cmp al, ' '
        je .ct_done
        cmp al, 0
        jne .ct_store
        dec esi
        jmp .ct_done
.ct_store:
        stosb
        dec ecx
        jnz .ct_loop
.ct_done:
        mov byte [edi], 0
        pop ecx
        ret

;---------------------------------------
; skip_spaces
;---------------------------------------
skip_spaces:
        lodsb
        cmp al, ' '
        je skip_spaces
        dec esi
        ret

;=======================================================================
; DATA
;=======================================================================
msg_usage:     db "Usage: mix <file1.wav> <file2.wav>", 0x0A, 0
msg_done:      db "Mix complete.", 0x0A, 0
msg_no_audio:  db "Error: audio not available", 0x0A, 0
msg_open_fail: db "Use short 44100 Hz stereo PCM16 WAV files (up to 65536 data bytes).", 0x0A, 0

arg_buf:       times 256 db 0
fname1:        times 128 db 0
fname2:        times 128 db 0
fd: dd 0
dest: dd 0
used: dd 0
chan_id:       dd 0
len1:          dd 0
len2:          dd 0
mix_samples:   dd 0

; Demand-paged buffers (v9.0 paging)
buf1:     times WAV_HDR_SIZE + MIX_BUF_SIZE db 0
buf2:     times WAV_HDR_SIZE + MIX_BUF_SIZE db 0
mix_out:  times MIX_BUF_SIZE db 0
