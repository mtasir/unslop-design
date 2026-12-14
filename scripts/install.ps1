param(
  [string]$Target = "all",
  [string]$Dest = "."
)
$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
python "$ScriptDir\..\cli\unslop.py" install --target $Target --dest $Dest --with-tokens
