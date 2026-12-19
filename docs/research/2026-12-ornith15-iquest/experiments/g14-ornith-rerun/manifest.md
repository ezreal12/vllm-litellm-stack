# g14-ornith-rerun — manifest

- 작성: task `w2` (wave 1, profile write), run `run_inst_af82cb368efc40538611_79`, 2026-12-09 KST
- 방법: `Get-Item`(크기) + `Get-FileHash -Algorithm SHA256`(해시)만 사용한 읽기 전용 조회. 파일·컨테이너·볼륨은 변경하지 않았다.
- 기준 디렉토리: `docs\research\2026-12-ornith15-iquest\experiments\g14-ornith-rerun\`

```powershell
$d = "docs\research\2026-12-ornith15-iquest\experiments\g14-ornith-rerun"
foreach ($f in "compose-exp.yml","bench-config.md","README.md","preflight-live.md","execute-commands.md") {
  $i = Get-Item (Join-Path $d $f)
  $h = Get-FileHash -Algorithm SHA256 -Path $i.FullName
  "{0}|{1}|{2}" -f $f, $i.Length, $h.Hash
}
```

## 파일 크기 · SHA256

| 파일 | 크기 (bytes) | SHA256 |
|---|---:|---|
| `compose-exp.yml` | 1,617 | `B7BA51B8A1D0AECAD8532D4B3544CB6C6ED282D98A349124F5F78E7E940477BE` |
| `bench-config.md` | 8,376 | `F86B0786AB9AC3F48867296460FA87C3226DBECE9002815B9823CF1E545A136E` |
| `README.md` | 9,180 | `3FE8A261D297317593E089934843E48DBA4AD4EB0BD06E3091EAA72A32C026D2` |
| `preflight-live.md` | 2,057 | `AE246592DE7611BB7CBA8B67D1E9BA8A28A770AA737FD5AE905C767F0BEAC39F` |
| `execute-commands.md` | 6,015 | `5F64574477E42CEAEBF5DAE6E7AD70FAC05D7266F99CF3DFCA6CDD183D6A2DB5` |

- `execute-commands.md` 해시는 이 문서 작성 직전 상태(작성 완료본)의 값이다. 이후 수정되면 이 표를 다시 뽑아야 한다.
