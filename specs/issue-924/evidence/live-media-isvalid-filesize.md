# Live verification: issue #924 (MediaOperations.IsValid / GetFileSize)

Command:

    $env:FLEXLIBS_REQUIRE_LIVE = "1"
    python -m pytest tests/operations/test_issue924_media_isvalid_filesize_live.py -m requires_live_project -q

run_mode (tests/live_status.json): live
Project: target_sandbox (tempdir copy of the Target .fwbackup; nothing written to a real project)
Run alone: no other live pytest process was running at the time.

Pre-state (read back from LCM after Media.Create of a nonexistent file):
  GetExternalPath = <sandbox>\LinkedFiles\LinkedFiles\AudioVisual\TEST_924_missing.wav

Post-state:
  IsValid = False, GetFileSize = -1 (missing file)
  With GetExternalPath raising FP_NullParameterError / FP_ParameterError / OSError
  on the live ops instance: IsValid = False, GetFileSize = -1, no NameError.

Result: PASS (4 passed)
