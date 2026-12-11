/*
 * RoLang -> C code generation.
 *
 * `rolang compile file.ro -o prog` parses and statically checks the
 * merged program (the same pipeline as `run`), then emits C11 source
 * and invokes the C compiler to link a native binary.
 *
 * Mapping (see SPEC.md §12):
 *   scalars            -> int64_t / double / _Bool / char*
 *   char               -> int64_t (code point)
 *   string             -> char* (NUL-terminated, heap owned)
 *   arrays [T]         -> Arr_T* (runtime arrays of the element type)
 *   classes            -> struct Class_* (fields in declaration order)
 *   Result[T, K]       -> Result_T structs (ok payload | kind+message)
 *   objects            -> struct Class_* * (heap, shared/aliased)
 *   functions/methods  -> static C functions: ro_fn_<name>, ro_m_<Class>_<m>
 *   `prt_`             -> ro_prt_ helper (the SAME formatter semantics
 *                         as the interpreter, minus the format-spec
 *                         counting: placeholders are resolved at runtime)
 *   `defer`            -> deferred-call stack + cleanup labels in each
 *                         function (calls run on every exit path)
 *   `expr?`            -> statement-expression check + goto cleanup,
 *                         returning err_result from the function
 *   globals            -> static C variables (initialized in main before
 *                         the user main runs, in source order)
 *
 * The interpreter remains the reference implementation; generated C
 * must agree with it on all checked programs (the test suite runs
 * compiled binaries side by side with interpreted output).
 */
#ifndef ROLANG_EMIT_H
#define ROLANG_EMIT_H

#include <stdio.h>

/* Emit C11 source for a checked program to `out`. Returns 0 on success.
 * (Program is defined by rolang.c before the include; emit.c is
 * textually included into rolang.c, not compiled separately.) */
int rolang_emit_c(void *prog, FILE *out);

#endif
