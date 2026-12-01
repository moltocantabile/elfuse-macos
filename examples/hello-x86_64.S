/* SPDX-License-Identifier: Apache-2.0 */
.global _start
.section .text
_start:
    mov $1, %rax
    mov $1, %rdi
    lea message(%rip), %rsi
    mov $message_end-message, %rdx
    syscall
    mov $60, %rax
    xor %rdi, %rdi
    syscall
.section .rodata
message:
    .ascii "elfuse generic guest OK\n"
message_end:
.section .note.GNU-stack,"",@progbits
