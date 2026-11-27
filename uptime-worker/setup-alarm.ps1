# One-time setup of the piggydipper.com downtime alarm (a free Cloudflare Worker that checks every minute).
# Scott runs this once. Steps: sign in to Cloudflare (a browser tab asks him to click Allow), create the little
# memory store, put the Worker online, and copy the Pushover keys already on this PC into the Worker's secrets.
# The keys are never printed or saved anywhere new. Log: setup-alarm-log.txt (holds no keys).
Set-Location $PSScriptRoot
$log = Join-Path $PSScriptRoot "setup-alarm-log.txt"
"Started $(Get-Date) as $env:USERNAME" | Out-File $log -Encoding utf8
try {
  $env:WRANGLER_SEND_METRICS = "false"
  "1/4 Signing in to Cloudflare (click Allow in the browser tab that opens)..." | Tee-Object $log -Append
  npx --yes wrangler login
  "2/4 Creating the memory store..." | Tee-Object $log -Append
  $out = npx wrangler kv namespace create piggydipper-state 2>&1 | Out-String
  $m = [regex]::Match($out, '([0-9a-f]{32})')
  if (-not $m.Success) { throw "Could not read the new store id. Output: $out" }
  (Get-Content wrangler.toml -Raw) -replace 'REPLACE_WITH_KV_ID', $m.Value | Set-Content wrangler.toml -Encoding utf8
  "3/4 Putting the alarm online..." | Tee-Object $log -Append
  npx wrangler deploy 2>&1 | Tee-Object $log -Append | Out-Null
  "4/4 Copying the Pushover keys into the alarm (nothing is shown)..." | Tee-Object $log -Append
  $kf = "C:\Users\scott\WriteRiff-QA\data\splash\pushover.json"
  $j = Get-Content $kf -Raw | ConvertFrom-Json
  $props = $j.PSObject.Properties
  $u = ($props | Where-Object { $_.Name -match 'user' } | Select-Object -First 1).Value
  $t = ($props | Where-Object { $_.Name -match 'token' } | Select-Object -First 1).Value
  if (-not $u -or -not $t) { throw "Could not find the user key and token in the key file." }
  $u | npx wrangler secret put PUSHOVER_USER 2>&1 | Out-Null
  $t | npx wrangler secret put PUSHOVER_TOKEN 2>&1 | Out-Null
  "DONE: the piggydipper.com alarm is running (checks every minute)." | Tee-Object $log -Append
} catch { "ERROR: $($_.Exception.Message)" | Tee-Object $log -Append }
Read-Host "Finished. Press Enter to close"
