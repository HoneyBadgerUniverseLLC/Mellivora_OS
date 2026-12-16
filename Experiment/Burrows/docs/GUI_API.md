## gui.inc — Burrows Desktop GUI

Wrapper functions for the `SYS_GUI` syscall (38) sub-functions. Provides a clean
calling convention for creating and managing windows in the Burrows desktop environment.
Requires `syscalls.inc`.

Burrows is a multi-app desktop. Every window owns a backing buffer, so an application
draws only into its own window no matter what else is on screen, and drawing calls use
window-relative coordinates. Windows belong to the process that created them and are
destroyed automatically when that process exits.

**Coordinate packing:** Many SYS_GUI sub-functions use `hi16:lo16` packed registers.
The `gui.inc` wrappers handle this packing automatically — you pass x, y, w, h as
separate registers.

### Window Management

| Function | Input | Output | Description |
| --- | --- | --- | --- |
| `gui_create_window` | EAX=x, EBX=y, ECX=w, EDX=h, ESI=title | EAX=win_id (0–15, -1=error) | Create a new window owned by the caller |
| `gui_destroy_window` | EAX=win_id | — | Destroy a window (only its owner may destroy it) |
| `gui_set_title` | EAX=win_id, ESI=title | — | Retitle a window you own |
| `gui_launch` | ESI=program name | EAX=task id, -1=error | Start another Burrows app without blocking the caller |
| `gui_quit_desktop` | — | — | Leave Burrows and return to the shell |

### Drawing

| Function | Input | Output | Description |
| --- | --- | --- | --- |
| `gui_fill_rect` | EAX=win_id, EBX=x, ECX=y, EDX=w, ESI=h, EDI=color | — | Fill rectangle in window |
| `gui_draw_text` | EAX=win_id, EBX=x, ECX=y, ESI=text, EDI=color | — | Draw text in window |
| `gui_draw_pixel` | EAX=win_id, EBX=x, ECX=y, ESI=color | — | Plot single pixel |

Coordinates are relative to the window's content area: `(0,0)` is the top-left pixel
below the title bar. Drawing to a window you do not own returns an error and changes
nothing.

### Clipboard

`SYS_CLIPBOARD_COPY` (55) stores up to 16 KB for any application to read back with
`SYS_CLIPBOARD_PASTE` (56), which returns the number of bytes copied and never writes
past the caller's buffer.

### Events & Compositing

| Function | Input | Output | Description |
| --- | --- | --- | --- |
| `gui_poll_event` | — | EAX=event type, EBX=param1, ECX=param2 | Poll for GUI event |
| `gui_compose` | — | — | Compose desktop to back buffer |
| `gui_flip` | — | — | Draw cursor, flip to screen, and yield the CPU |

`gui_poll_event` routes keyboard input by focus: only the process that owns the focused
window receives `EVT_KEY_PRESS`. Mouse clicks are delivered in window coordinates, and
clicks on the desktop chrome (title bar, close button, taskbar, start menu) are handled
by the window manager instead. `gui_flip` performs a cooperative yield, which is how
several GUI applications share the CPU.

### Themes

| Function | Input | Output | Description |
| --- | --- | --- | --- |
| `gui_get_theme` | EAX=dest buffer (48 bytes) | — | Copy current theme data |
| `gui_set_theme` | EAX=source buffer (48 bytes) | — | Apply theme and persist it to `burrows.cfg` |

### Event Types

Returned in EAX by `gui_poll_event`:

| Constant | Value | Description |
| --- | --- | --- |
| `EVT_NONE` | 0 | No event pending |
| `EVT_MOUSE_CLICK` | 1 | Mouse button pressed |
| `EVT_MOUSE_MOVE` | 2 | Mouse position changed |
| `EVT_KEY_PRESS` | 3 | Keyboard key pressed |
| `EVT_CLOSE` | 4 | Window close requested |

### Example: Simple GUI Application

```nasm
%include "syscalls.inc"
%include "lib/gui.inc"

start:
        ; Create a window at (100, 80), 200x150
        mov eax, 100
        mov ebx, 80
        mov ecx, 200
        mov edx, 150
        mov esi, title
        call gui_create_window
        mov [win], eax

        ; Fill background
        mov eax, [win]
        xor ebx, ebx
        xor ecx, ecx
        mov edx, 200
        mov esi, 150
        mov edi, 0x404060
        call gui_fill_rect

        ; Draw text
        mov eax, [win]
        mov ebx, 20
        mov ecx, 40
        mov esi, message
        mov edi, 0xFFFFFF
        call gui_draw_text

.loop:
        call gui_compose
        call gui_flip
        call gui_poll_event
        cmp eax, EVT_CLOSE
        jne .loop

        mov eax, [win]
        call gui_destroy_window
        mov eax, SYS_EXIT
        xor ebx, ebx
        int 0x80

title:   db "My App", 0
message: db "Hello, Burrows!", 0

section .bss
win:     resd 1
```

---

