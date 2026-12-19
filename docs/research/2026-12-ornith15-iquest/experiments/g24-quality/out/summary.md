# Quality summary: iquest14

- endpoint: `http://127.0.0.1:18014/v1`
- total: 12
- passed: 3
- failed: 9

| # | id | pass | finish_reason | failed checks |
|---:|---|---|---|---|
| 01 | py_fib | FAIL | length | no_line_repeated_10x |
| 02 | py_dedupe | FAIL | length | no_line_repeated_10x |
| 03 | py_regex_email | PASS | length | - |
| 04 | py_wordcount | PASS | length | - |
| 05 | py_retry | FAIL | length | last_code_fence_closed |
| 06 | py_bst | FAIL | length | no_line_repeated_10x |
| 07 | js_debounce | FAIL | length | no_line_repeated_10x |
| 08 | ts_interface | FAIL | length | last_code_fence_closed, no_line_repeated_10x |
| 09 | go_http | FAIL | length | last_code_fence_closed, no_line_repeated_10x |
| 10 | rust_parse | PASS | length | - |
| 11 | sql_groupby | FAIL | length | no_line_repeated_10x |
| 12 | bugfix_offbyone | FAIL | length | no_line_repeated_10x |
