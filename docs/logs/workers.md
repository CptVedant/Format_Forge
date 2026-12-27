# Workers change log

## 2026-12-27 - final_touches - source review
- app/workers/pool_manager.py passes OpenCL support independently of NVENC. Limit GPU-assisted preparation to two concurrent frames to bound buffer use. tests/test_gpu_pixels.py exercised parallel conversions, CPU retry and cancellation. See [core results](core.md).

## 2026-12-26 20:38 — feat/core-controller — feat(core): coordinate conversion batches
- Files: app/workers/pool_manager.py, tests/test_controller.py, docs/logs/workers.md
- What changed: Exposed lock-protected activity and manager completion so the controller prevents overlapping runs and waits for cleanup on shutdown. Kept the worker queues as the progress interface.
- Why: FR-39, FR-50, FR-84 and FR-90. Closing the application must allow the active journal to finish cleaning up.
- Tests: Controller cancellation during preflight prevented dispatch and left no destination. Closing during conversion drained the active batch and released all temporary files. All 149 tests passed on Python 3.11.18 and 3.14.2.
- Follow-ups: Exercise [GUI cancellation](../end_to_end_checks.md#worker-cancellation-and-parallel-output) and the creation-time warning in the Status tab.

## 2026-12-26 20:08 — feat/workers-thumbnails — feat(workers): run batches and load thumbnails
- Files: app/workers/__init__.py, app/workers/task.py, app/workers/events.py, app/workers/pool_manager.py, tests/test_task.py, tests/test_events.py, tests/test_pool_manager.py, docs/logs/workers.md, docs/end_to_end_checks.md, docs/logs/open_tickets.md
- What changed: Snapshot resolved plan rows, send progress and summaries through queues and collect command diagnostics. Limit conversion threads, cap NVENC sessions, isolate failures and stop running processes on cancel. Preserve completed files, count unfinished rows and allow the next run.
- Why: FR-20, FR-30 through FR-33, FR-39, FR-72, FR-84, FR-88 through FR-91, Spec 3.3 through 3.5, 6.5, 6.7 and 13.3.
- Tests: Both Python 3.11.18 and 3.14.2 passed all 125 tests with zero failures and skips. Repeated 1,2,3,2,3 CPU and hardware runs matched sequential decoded MD5s across four generated inputs. Hardware runs checked for software retries. CPU covered JPEG, PNG, WebP and AVIF. The first parallel hardware run failed during folder setup. See [core](core.md) for the fix.
- Follow-ups: Sequential remains the default pending the full corpus. [Worker and GUI checks](../end_to_end_checks.md#worker-cancellation-and-parallel-output) include progress, warning display, console and cancellation. [SO-6](closed_tickets.md#v1-input-formats-so-6) is deferred.
