#!/usr/bin/env python3
"""Execute a pinned Newman collection and emit hash-bound API verification evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

PINNED_NEWMAN = "6.2.1"


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def redact(value, secrets):
    if isinstance(value, str):
        for secret in secrets:
            if secret:
                value = value.replace(secret, "[REDACTED]")
        return value
    if isinstance(value, list):
        return [redact(item, secrets) for item in value]
    if isinstance(value, dict):
        return {key: redact(item, secrets) for key, item in value.items()}
    return value


def successful(exit_code, total, failed, failures):
    return exit_code == 0 and total > 0 and failed == 0 and not failures


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--newman", required=True, help="explicit Newman executable")
    p.add_argument("--collection", required=True)
    p.add_argument("--output", required=True, help="new evidence directory")
    p.add_argument("--timeout-seconds", type=int, default=900)
    p.add_argument("--env-var", action="append", default=[], metavar="KEY=VALUE")
    args = p.parse_args()
    output = Path(args.output).absolute()
    output.mkdir(parents=True, exist_ok=False)
    collection = Path(args.collection)
    result = {"status": "FAIL", "newman_version_required": PINNED_NEWMAN}
    try:
        if collection.is_symlink() or not collection.is_file():
            raise ValueError("collection must be a regular, non-symlink file")
        if args.timeout_seconds < 1 or args.timeout_seconds > 86400:
            raise ValueError("timeout must be in 1..86400 seconds")
        data = json.loads(collection.read_text())
        if data.get("info", {}).get("schema") != "https://schema.getpostman.com/json/collection/v2.1.0/collection.json":
            raise ValueError("input is not a Postman Collection v2.1 JSON document")
        for variable in args.env_var:
            if "=" not in variable or not variable.split("=", 1)[0]:
                raise ValueError("environment overrides must use KEY=VALUE")
        secrets = [value.split("=", 1)[1] for value in args.env_var]
        version = subprocess.run([args.newman, "--version"], text=True, capture_output=True, timeout=20)
        actual = version.stdout.strip()
        result.update({"newman_version": actual, "collection_sha256": sha256(collection),
                       "collection": str(collection.resolve())})
        if version.returncode or actual != PINNED_NEWMAN:
            raise ValueError("expected Newman " + PINNED_NEWMAN + ", got " + actual)
        report_path, log_path = output / "newman.json", output / "newman.log"
        command = [args.newman, "run", str(collection.resolve()), "--reporters", "cli,json",
                   "--reporter-json-export", str(report_path)]
        for value in args.env_var:
            command += ["--env-var", value]
        try:
            proc = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  timeout=args.timeout_seconds, check=False)
            log_path.write_text(redact(proc.stdout, secrets))
            safe_command = [arg if not arg.startswith("--env-var") else arg for arg in command]
            for index, arg in enumerate(safe_command[:-1]):
                if arg == "--env-var":
                    safe_command[index + 1] = safe_command[index + 1].split("=", 1)[0] + "=[REDACTED]"
            result.update({"command": safe_command, "exit_code": proc.returncode, "log": log_path.name})
        except subprocess.TimeoutExpired as exc:
            output_text = exc.stdout or ""
            if isinstance(output_text, bytes):
                output_text = output_text.decode(errors="replace")
            log_path.write_text(redact(output_text, secrets))
            result.update({"command": ["[REDACTED_COMMAND]"], "exit_code": 124, "timeout": True, "log": log_path.name})
        if report_path.is_file():
            report = redact(json.loads(report_path.read_text()), secrets)
            report_path.write_text(json.dumps(report, indent=2) + "\n")
            run_summary = report.get("run", {})
            stats = run_summary.get("stats", {})
            assertions = stats.get("assertions", {})
            failures = run_summary.get("failures", [])
            result.update({"assertions_total": assertions.get("total", 0),
                           "assertions_failed": assertions.get("failed", 0),
                           "request_total": stats.get("requests", {}).get("total", 0),
                           "failures": failures, "newman_report": report_path.name})
            if successful(result["exit_code"], result["assertions_total"],
                          result["assertions_failed"], failures):
                result["status"] = "PASS"
    except Exception as exc:
        result["error"] = str(exc)
    (output / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
