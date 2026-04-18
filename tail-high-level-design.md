# Tail Command High-Level Design

## 1. Purpose
Design a `tail` utility that returns the last `N` lines of a file (default `N=10`) with a clear path from a simple baseline implementation to an interview-ready optimized version for large files.

This document defines architecture, algorithm choices, tradeoffs, and validation strategy. It intentionally does not include code.

## 2. Design Goals
- Match expected Unix-like behavior for supported flags.
- Keep CLI behavior simple and predictable.
- Provide a baseline approach that is easy to explain first.
- Provide an optimized approach that is memory efficient on large files.
- Cleanly separate argument handling, file I/O, and output formatting.

## 3. Scope
### In Scope
- File input mode.
- Default last 10 lines.
- Configurable line count via `-n N`.
- Robust error handling for common invalid inputs.

### Out of Scope (Initial Version)
- Follow mode (`-f`).
- Byte mode (`-c`).
- Multi-file mode with filename headers.
- Advanced GNU compatibility flags.

## 4. External Interface
### CLI
- `tail <file>`
- `tail -n <N> <file>`

### Output
- Writes selected lines to stdout in original order.
- Writes errors to stderr.
- Returns non-zero exit status on failures.

## 5. High-Level Architecture
Use a small layered flow:

1. **Argument Parser**
   - Validates flags and arguments.
   - Produces a normalized config object: `{ filePath, lineCount }`.
2. **Execution Coordinator**
   - Validates file access.
   - Selects strategy (baseline or optimized).
3. **Read Strategy**
   - **Baseline strategy**: read full file and keep last `N` lines.
   - **Optimized strategy**: scan from file end in chunks to find suffix quickly.
4. **Output Writer**
   - Emits exact selected content to stdout.
5. **Error Adapter**
   - Maps internal failures to user-facing stderr messages and exit codes.

This decomposition helps interview discussion because each component has a single responsibility.

## 6. Data Flow
1. Parse CLI args.
2. Validate `N` and file path/readability.
3. Choose strategy:
   - Baseline for initial correctness explanation.
   - Optimized for large-file readiness.
4. Obtain final line slice.
5. Print output.

## 7. Algorithm Design
## 7.1 Baseline Algorithm (First-Pass)
### Idea
Load full file content, split into lines, return last `N`.

### Complexity
- Time: `O(file_size)`
- Space: `O(file_size)`

### Interview Positioning
Good as a correctness-first starting point, but not acceptable for large files due to memory use.

## 7.2 Optimized Algorithm (Target)
### Idea
Read backwards from end of file in fixed-size chunks. Count newline delimiters until enough lines are located, then emit only the required suffix.

### Steps
1. Open file in random-access mode.
2. Seek to end.
3. Repeatedly read chunks moving backward.
4. Count newline bytes while accumulating just enough suffix data.
5. Stop when at least `N` line breaks are found (or start of file reached).
6. Reconstruct and output only the last `N` lines in forward order.

### Complexity
- Time: proportional to scanned tail region; worst case `O(file_size)`.
- Space: roughly `O(output_size + chunk_size_overhead)`, not `O(file_size)`.

### Why This Meets Optimization Goals
- Avoids loading full file.
- Memory scales with requested output, not total file length.
- Efficient when `N` is small relative to file size.

## 8. Edge Case Handling
- **Empty file**: print nothing, success.
- **`N=0`**: print nothing, success.
- **File has fewer than `N` lines**: print full file.
- **No trailing newline**: last logical line still counted.
- **Very long lines**: algorithm remains correct even if one line spans many chunks.
- **Chunk boundary splits line**: merge fragment boundaries before final slicing.

## 9. Error Model
### User/Usage Errors
- Missing file arg.
- Unknown flag.
- Invalid `-n` value (non-integer, negative where unsupported).

### File/System Errors
- File not found.
- Permission denied.
- Read failures.

### Error Output Contract
- Concise, actionable stderr message.
- Non-zero exit code.

## 10. Strategy Selection
Two interview-friendly ways to present:

1. **Evolution model**
   - Implement baseline first, then refactor to optimized strategy.
2. **Pluggable strategy model**
   - Keep both behind a strategy interface for clarity and testability.

Either works; evolution model is often easiest in an interview narrative.

## 11. Test Design
### Correctness Tests
- Default behavior (`N=10`).
- `-n 1`, `-n 5`, `-n 0`.
- Exactly `N` lines, fewer than `N` lines, empty file.
- File without trailing newline.
- Long-line content.

### Error Tests
- Missing arguments.
- Invalid `N`.
- Missing/unreadable file.

### Performance Tests
- Very large file where `N` is small.
- Verify memory behavior does not scale with total file size.

## 12. Interview Talking Points
- Start with a simple correct solution.
- Identify memory bottleneck explicitly.
- Introduce backward chunk scan and explain newline counting.
- Call out boundary correctness (chunk splits, missing trailing newline).
- Discuss complexity and practical performance.

## 13. Future Extensions
- `-f` follow mode with incremental reads.
- `-c` byte-based tails.
- Multi-file support with headers.
- stdin support for pipeline compatibility.

