param(
  [string]$Target = "all",
  [string]$Dest = ".",
  [string]$Preset = "editorial-paper"
)
$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
python "$ScriptDir\..\cli\unslop.py" install --target $Target --dest $Dest --preset $Preset
