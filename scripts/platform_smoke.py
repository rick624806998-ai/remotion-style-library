#!/usr/bin/env python3
"""Run an evidence-based platform smoke test of the packaged Skill.

Standard library only. The working project is always outside the Skill.
No dependency installation is authorized unless --install is supplied.
--render adds two small real Remotion keyframe renders, not a full-video QA.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]
MANAGE = SKILL / "scripts" / "manage.py"
TEMPLATE = SKILL / "assets" / "template"
SMOKE_STYLES = ("doodle", "three-d")


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def inside(path: Path, parent: Path) -> bool:
    return path == parent or parent in path.parents


def sha256(path: Path) -> str:
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def host_info() -> dict:
    system = platform.system()
    machine = platform.machine()
    normalized = machine.lower()
    if normalized in {"amd64", "x86_64", "x64"}:
        arch = "x64"
    elif normalized in {"arm64", "aarch64"}:
        arch = "arm64"
    else:
        arch = normalized or "unknown"
    family = {"Windows": "windows", "Darwin": "macos", "Linux": "linux"}.get(
        system, system.lower() or "unknown"
    )
    release = platform.release()
    wsl = system == "Linux" and (
        "microsoft" in release.lower()
        or bool(os.environ.get("WSL_INTEROP"))
        or bool(os.environ.get("WSL_DISTRO_NAME"))
    )
    return {
        "system": system,
        "family": family,
        "machine": machine,
        "architecture": arch,
        "platformKey": family + "-" + arch,
        "release": release,
        "platform": platform.platform(),
        "macOSVersion": platform.mac_ver()[0] if system == "Darwin" else None,
        "libc": list(platform.libc_ver()) if system == "Linux" else None,
        "isWSL": wsl,
        "pythonVersion": platform.python_version(),
        "pythonExecutable": sys.executable,
    }


def tail(path: Path, limit: int = 4000) -> str:
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")[-limit:]


class SmokeFailure(RuntimeError):
    pass


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project", type=Path,
        help="New or empty working directory outside the Skill; default: a fresh OS temporary directory.",
    )
    parser.add_argument(
        "--report", type=Path,
        help="JSON evidence report path; default: report.json alongside the temporary project.",
    )
    parser.add_argument(
        "--install", action="store_true",
        help="Explicitly allow manage bootstrap --install (npm/browser/pip network downloads).",
    )
    parser.add_argument(
        "--render", action="store_true",
        help="Actually render the copied A-showcase midpoint of Doodle and ThreeD at scale 0.35 and inspect the output files.",
    )
    parser.add_argument(
        "--expect-platform",
        choices=["windows-x64", "linux-x64", "linux-arm64", "macos-x64", "macos-arm64"],
        help="CI guard: fail if the actual Python host OS/architecture differs from this label.",
    )
    parser.add_argument(
        "--step-timeout", type=int, default=1800,
        help="Maximum seconds per manage command, including an explicitly requested install (default 1800).",
    )
    return parser


def main(argv=None) -> int:
    args = make_parser().parse_args(argv)
    if args.step_timeout <= 0:
        raise SystemExit("--step-timeout must be positive")
    for output in (sys.stdout, sys.stderr):
        if hasattr(output, "reconfigure"):
            output.reconfigure(encoding="utf-8", errors="replace")

    run_id = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
    run_root = Path(tempfile.mkdtemp(prefix="remotion-platform-smoke-"))
    project = args.project.expanduser().resolve() if args.project else run_root / "project"
    report_path = args.report.expanduser().resolve() if args.report else run_root / "report.json"
    log_directory = report_path.parent / (report_path.stem + "." + run_id + ".logs")
    # An explicit report may be inside the future project. Keep init's logs outside it
    # until init has run, rather than making the target nonempty before manage init.
    if inside(log_directory, project) or inside(log_directory, SKILL):
        log_directory = run_root / "logs"

    host = host_info()
    selected = ["preflight", "init", "baseline-identity", "bootstrap", "doctor", "doctor-report", "check", "switch", "switch-plan"]
    if args.render:
        selected.extend("render-" + style for style in SMOKE_STYLES)
        selected.append("render-artifacts")
    report = {
        "schemaVersion": 1,
        "runId": run_id,
        "startedAt": utc_now(),
        "skillDirectory": str(SKILL),
        "manageEntrypoint": str(MANAGE),
        "manageSha256AtStart": sha256(MANAGE) if MANAGE.is_file() else None,
        "workingProject": str(project),
        "reportFile": str(report_path),
        "logDirectory": str(log_directory),
        "host": host,
        "requested": {"install": args.install, "render": args.render, "expectedPlatform": args.expect_platform},
        "networkPolicy": "Explicit dependency downloads allowed" if args.install else "No dependency install requested; bootstrap runs without --install and npm/pip offline environment flags are set",
        "validationLevel": "basic-and-two-keyframe-render" if args.render else "basic-without-render",
        "stages": [{"name": name, "status": "not_run"} for name in selected],
        "render": {"requested": args.render, "status": "not_run" if args.render else "skipped", "styles": list(SMOKE_STYLES), "frames": [], "framesByStyle": {}, "scale": 0.35, "artifacts": []},
        "limitations": [
            "A successful run describes this actual host and selected commands only.",
            "A no-render run is not proof that rendering works.",
            "The optional two-keyframe render is not a complete ten-style video/audio/visual acceptance test.",
            "This script does not validate Codex, Claude Code or WorkBuddy client discovery or permissions.",
            "A Windows/WSL success does not certify Linux ARM64 or either macOS architecture.",
        ],
        "allSelectedChecksPass": False,
    }
    stages = {stage["name"]: stage for stage in report["stages"]}
    environment = os.environ.copy()
    environment["PYTHONUTF8"] = "1"
    environment["PYTHONIOENCODING"] = "utf-8"
    if not args.install:
        environment["npm_config_offline"] = "true"
        environment["PIP_NO_INDEX"] = "1"

    def evaluate(name: str, callback):
        stage = stages[name]
        start = time.monotonic()
        stage.update(status="running", startedAt=utc_now())
        try:
            result = callback()
            if result is not None:
                stage["result"] = result
            stage["status"] = "pass"
            return result
        except Exception as error:
            stage.update(status="fail", error=str(error))
            raise SmokeFailure(name + ": " + str(error)) from error
        finally:
            stage["durationSeconds"] = round(time.monotonic() - start, 3)

    def command(name: str, manage_args: list[str], cwd: Path):
        def invoke():
            cmd = [sys.executable, str(MANAGE), *[str(arg) for arg in manage_args]]
            stdout = log_directory / (name + ".stdout.log")
            stderr = log_directory / (name + ".stderr.log")
            stages[name].update(command=cmd, cwd=str(cwd), stdoutLog=str(stdout), stderrLog=str(stderr))
            print("[" + name + "] manage " + " ".join(str(arg) for arg in manage_args), flush=True)
            with stdout.open("wb") as out, stderr.open("wb") as err:
                completed = subprocess.run(cmd, cwd=cwd, env=environment, stdout=out, stderr=err, timeout=args.step_timeout, check=False)
            stages[name].update(returnCode=completed.returncode, stdoutTail=tail(stdout), stderrTail=tail(stderr))
            if completed.returncode != 0:
                raise SmokeFailure("manage command returned " + str(completed.returncode) + "; see " + str(stderr))
            return {"returnCode": completed.returncode}
        return evaluate(name, invoke)

    failure = None
    try:
        def preflight():
            if not MANAGE.is_file() or not (TEMPLATE / "package-lock.json").is_file():
                raise SmokeFailure("Packaged manage.py and template lockfile are required; point to a complete Skill package.")
            if inside(project, SKILL):
                raise SmokeFailure("--project must be outside the Skill; the template is not a smoke-test workspace.")
            if project.exists() and (not project.is_dir() or any(project.iterdir())):
                raise SmokeFailure("--project must be new or empty; existing user work is preserved.")
            if args.expect_platform and host["platformKey"] != args.expect_platform:
                raise SmokeFailure("Actual host " + host["platformKey"] + " does not match requested CI platform " + args.expect_platform)
            project.parent.mkdir(parents=True, exist_ok=True)
            log_directory.mkdir(parents=True, exist_ok=True)
            return {"projectOutsideSkill": True, "projectNewOrEmpty": True, "actualPlatform": host["platformKey"]}
        evaluate("preflight", preflight)

        init_args = ["init", "--project", str(project), "--mode", "baseline"]
        bundled_windows_dependencies = host["platformKey"] == "windows-x64" and (TEMPLATE / "node_modules/@remotion/cli/remotion-cli.js").is_file()
        if bundled_windows_dependencies:
            init_args.append("--offline")
        report["usedBundledWindowsDependencies"] = bundled_windows_dependencies
        command("init", init_args, project.parent)

        def inspect_baseline():
            shipped_content=read_json(TEMPLATE/'content/hotpot.json');copied_content=read_json(project/'content/hotpot.json')
            marker=read_json(project/'.skill-project.json');policy=read_json(project/'content/presentation-policy.json')
            if copied_content.get('id')!=shipped_content.get('id') or marker.get('baselineContentId')!=shipped_content.get('id') or marker.get('mode')!='baseline':
                raise SmokeFailure('Copied baseline identity differs from the current packaged content.')
            if policy.get('purpose')!='template_demo' or sha256(project/'content/presentation-policy.json')!=sha256(TEMPLATE/'content/presentation-policy.json'):
                raise SmokeFailure('Baseline init must preserve the current template_demo policy/proof bytes.')
            if sha256(project/'styles/baseline-lock.json')!=sha256(TEMPLATE/'styles/baseline-lock.json'):
                raise SmokeFailure('Frozen baseline lock changed during init.')
            return {'contentId':copied_content['id'],'treatmentId':copied_content.get('treatment_id'),'purpose':policy['purpose'],'durationFrames':copied_content.get('durationInFrames'),'policyAndLockBytesPreserved':True,'approvalScope':'Packaged A references only. Optional smoke keyframes are not new complete-video QA; B has no encoded approval.'}
        evaluate('baseline-identity',inspect_baseline)

        bootstrap_args = ["bootstrap", "--project", str(project)]
        if args.install:
            bootstrap_args.append("--install")
        command("bootstrap", bootstrap_args, project)
        command("doctor", ["doctor", "--project", str(project)], project)

        def inspect_doctor():
            path = project / "docs/environment-check.json"
            result = read_json(path)
            if result.get("all_pass") is not True:
                raise SmokeFailure("doctor JSON did not explicitly record all_pass=true")
            return {"file": str(path), "sha256": sha256(path), "all_pass": True, "checks": result.get("checks", [])}
        evaluate("doctor-report", inspect_doctor)
        command("check", ["check", "--project", str(project)], project)
        command("switch", ["switch", "--project", str(project), "--from", "doodle", "--style", "paper", "--variant", "B"], project)

        def inspect_switch():
            previous_path = project / "plans/doodle.json"
            target_path = project / "plans/paper.B.json"
            previous = read_json(previous_path)
            target = read_json(target_path)
            valid = (
                previous.get("styleId") == "doodle" and target.get("styleId") == "paper"
                and target.get("variant") == "B"
                and previous.get("contentHash") == target.get("contentHash")
                and previous.get("fingerprint") != target.get("fingerprint")
                and previous.get("scenes") != target.get("scenes")
                and target.get("reusePreviousStoryboard") is False
                and target.get("purpose")=="template_demo" and isinstance(target.get("showcase"),dict)
                and target["showcase"].get("duration",0)>=(target.get("durationInFrames",0)+2)//3
            )
            if not valid:
                raise SmokeFailure("Cross-style switch did not preserve content and rebuild an independent Paper B storyboard.")
            return {"previousFile": str(previous_path), "targetFile": str(target_path), "previousFingerprint": previous.get("fingerprint"), "targetFingerprint": target.get("fingerprint"), "contentPreserved": True, "storyboardRebuilt": True}
        evaluate("switch-plan", inspect_switch)

        if args.render:
            render_output = project / "out/platform-smoke"
            sample_frames={}
            for style in SMOKE_STYLES:
                showcase=read_json(project/'styles'/f'{style}.storyboard.json')['showcase']['A']
                sample_frames[style]=showcase['from']+showcase['duration']//2
            report['render']['framesByStyle']=sample_frames
            report['render']['frames']=sorted(set(sample_frames.values()))
            for style in SMOKE_STYLES:
                command("render-" + style, ["render", "--project", str(project), "--style", style, "--variant", "A", "--frames", str(sample_frames[style]), "--scale", "0.35", "--out", str(render_output)], project)

            def inspect_renders():
                artifacts = []
                for style in SMOKE_STYLES:
                    image = render_output / "frames" / style / f"element-{sample_frames[style]:03d}.jpeg"
                    if not image.is_file() or image.stat().st_size < 256:
                        raise SmokeFailure("Missing/nonempty rendered artifact: " + str(image))
                    with image.open("rb") as stream:
                        if stream.read(2) != b"\xff\xd8":
                            raise SmokeFailure("Expected a JPEG render: " + str(image))
                    artifacts.append({"style": style, "frame": sample_frames[style], "file": str(image), "bytes": image.stat().st_size, "sha256": sha256(image)})
                report["render"].update(status="pass", artifacts=artifacts)
                return artifacts
            evaluate("render-artifacts", inspect_renders)

        report["allSelectedChecksPass"] = all(stage["status"] == "pass" for stage in report["stages"])
    except (SmokeFailure, OSError, subprocess.SubprocessError) as error:
        failure = str(error)
        report["error"] = failure
        if args.render and report["render"]["status"] != "pass":
            attempted = any(stages.get("render-" + style, {}).get("status") in {"running", "pass", "fail"} for style in SMOKE_STYLES)
            report["render"]["status"] = "fail" if attempted else "not_run"
    except KeyboardInterrupt:
        failure = "Interrupted by user; unfinished checks are not passed."
        report["error"] = failure
        for stage in report["stages"]:
            if stage["status"] == "running":
                stage["status"] = "interrupted"
    finally:
        report["completedAt"] = utc_now()
        report["manageSha256AtEnd"] = sha256(MANAGE) if MANAGE.is_file() else None
        report["status"] = "pass" if report["allSelectedChecksPass"] else "fail"
        report["platformConclusion"] = (
            "Basic checks and two keyframe renders passed on this actual host."
            if report["allSelectedChecksPass"] and args.render else
            "Basic checks passed on this actual host; rendering was not executed."
            if report["allSelectedChecksPass"] else
            "Validation did not complete successfully; inspect failed/not_run stages."
        )
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": report["status"], "platform": host["platformKey"], "isWSL": host["isWSL"], "validationLevel": report["validationLevel"], "renderStatus": report["render"]["status"], "report": str(report_path)}, ensure_ascii=False, indent=2))
        if failure:
            print("ERROR: " + failure, file=sys.stderr)
    return 0 if report["allSelectedChecksPass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
