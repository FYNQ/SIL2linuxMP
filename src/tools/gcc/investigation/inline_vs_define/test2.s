	.file	"test2.c"
	.text
	.p2align 4,,15
	.globl	msecs_to_jiffies
	.type	msecs_to_jiffies, @function
msecs_to_jiffies:
.LFB11:
	.cfi_startproc
	movl	%edi, %eax
	movl	$1717986919, %edx
	sarl	$31, %edi
	imull	%edx
	sarl	$2, %edx
	subl	%edi, %edx
	movslq	%edx, %rax
	ret
	.cfi_endproc
.LFE11:
	.size	msecs_to_jiffies, .-msecs_to_jiffies
	.p2align 4,,15
	.globl	__msecs_to_jiffies
	.type	__msecs_to_jiffies, @function
__msecs_to_jiffies:
.LFB12:
	.cfi_startproc
	movl	%edi, %eax
	movl	$1717986919, %edx
	sarl	$31, %edi
	imull	%edx
	sarl	$2, %edx
	subl	%edi, %edx
	movslq	%edx, %rax
	ret
	.cfi_endproc
.LFE12:
	.size	__msecs_to_jiffies, .-__msecs_to_jiffies
	.section	.rodata.str1.1,"aMS",@progbits,1
.LC0:
	.string	"%lu\n"
	.section	.text.startup,"ax",@progbits
	.p2align 4,,15
	.globl	main
	.type	main, @function
main:
.LFB13:
	.cfi_startproc
	subq	$8, %rsp
	.cfi_def_cfa_offset 16
	movl	$10, %esi
	movl	$.LC0, %edi
	xorl	%eax, %eax
	call	printf
	xorl	%eax, %eax
	addq	$8, %rsp
	.cfi_def_cfa_offset 8
	ret
	.cfi_endproc
.LFE13:
	.size	main, .-main
	.ident	"GCC: (Debian 4.7.2-5) 4.7.2"
	.section	.note.GNU-stack,"",@progbits
