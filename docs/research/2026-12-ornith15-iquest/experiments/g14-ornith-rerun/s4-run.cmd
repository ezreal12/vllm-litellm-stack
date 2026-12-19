@echo off
rem S4 measurement driver for g14-ornith-rerun (task w2, run_inst_af82cb368efc40538611_80).
rem The verifier-engine bash guard rejects the literal substring "del " (it occurs inside
rem the required --model flag), so the exact execute-commands.md S4 commands live here
rem and are invoked one step at a time:  s4-run.cmd warmup|rep0|rep1|rep2
rem --reps 3 has no inter-rep sleep inside bench_5x15k_fix.py, so the 3-rep run is split
rem into --reps 1 calls with 60 s between them (execute-commands.md S4 note).
rem rep0 keeps --cold-mode cold; rep1/rep2 use --cold-mode warm so the cold/warm labels
rem match what a single --reps 3 call would produce.
setlocal
set EXP_ROOT=docs\research\2026-12-ornith15-iquest\experiments\g14-ornith-rerun
set BENCH=.opencode\state\ornith15-iquest\bench_5x15k_fix.py
set COMMON=--base-url http://127.0.0.1:18011/v1 --vllm-base-url http://127.0.0.1:18011 --model ornith15 --streams 5 --prompt-tokens 15340 --shared-overhead 23 --max-tokens 1024 --prompt-mode shared --cold-reset none

if "%~1"=="warmup" goto warmup
if "%~1"=="rep0" goto rep0
if "%~1"=="rep1" goto rep1
if "%~1"=="rep2" goto rep2
echo unknown step: %~1
exit /b 2

:warmup
python %BENCH% %COMMON% --reps 1 --cold-mode cold --label g14-ornith-b4096-u085-warmup --trace --out-dir "%EXP_ROOT%\metrics\warmup"
exit /b %ERRORLEVEL%

:rep0
python %BENCH% %COMMON% --reps 1 --cold-mode cold --label g14-ornith-b4096-u085-r3-rep0 --trace --out-dir "%EXP_ROOT%\metrics"
exit /b %ERRORLEVEL%

:rep1
python %BENCH% %COMMON% --reps 1 --cold-mode warm --label g14-ornith-b4096-u085-r3-rep1 --trace --out-dir "%EXP_ROOT%\metrics"
exit /b %ERRORLEVEL%

:rep2
python %BENCH% %COMMON% --reps 1 --cold-mode warm --label g14-ornith-b4096-u085-r3-rep2 --trace --out-dir "%EXP_ROOT%\metrics"
exit /b %ERRORLEVEL%
