#!/usr/bin/env python3
"""One-attempt isolated guide reconstruction runner. Python 3.9+."""
import argparse
import hashlib
import ipaddress
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import shlex
import subprocess
import sys
import time
import uuid
import tempfile

ROOT = Path(__file__).resolve().parent
IMAGE_LABEL = "com.teaching-pipeline.runner"
OWNER_LABEL = "com.teaching-pipeline.invocation"
DENY_PARTS = {
    ".git", ".opencode", ".pi", ".codex", ".claude", ".cursor", ".agents", ".env",
    "target", "build", "dist", "node_modules", "__pycache__",
}
DENY_NAMES = {"agents.md", "dockerfile", "docker-compose.yml"}
DENY_EXTS = {".pem", ".key", ".p12", ".pfx", ".jar", ".war", ".zip", ".class"}
SECRET_NAME = re.compile(r"(secret|credential|private[-_]?key|api[-_]?token)", re.I)
SECRET_VALUE = re.compile(
    rb"(?im)^\s*(?:password|passwd|secret|api[_-]?key|access[_-]?token)\s*[:=]\s*['\"]?[^$\s{][^\r\n]{3,}"
)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def redact(value, secret):
    if isinstance(value, str):
        return value.replace(secret, "[REDACTED_PROVIDER_KEY]") if secret else value
    if isinstance(value, list):
        return [redact(item, secret) for item in value]
    if isinstance(value, dict):
        return {key: redact(item, secret) for key, item in value.items()}
    return value


def _secret_strings(value):
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [secret for item in value.values() for secret in _secret_strings(item)]
    if isinstance(value, list):
        return [secret for item in value for secret in _secret_strings(item)]
    return []


def redact_secrets(text, secrets):
    for secret in secrets:
        if secret:
            text = text.replace(secret, "[REDACTED_CREDENTIAL]")
    return text


CODEX_AUTH_FIELDS = {"OPENAI_API_KEY", "tokens", "auth_mode", "last_refresh"}
FINDING_FIELDS = {"step", "file", "expected", "actual", "evidence"}


def filter_codex_auth(payload):
    """Accept credential data only; reject config and arbitrary auth fields."""
    if not isinstance(payload, dict) or set(payload) - CODEX_AUTH_FIELDS:
        raise ValueError("Codex auth JSON contains unsupported fields")
    if payload.get("OPENAI_API_KEY") is not None and not isinstance(payload["OPENAI_API_KEY"], str):
        raise ValueError("invalid Codex API key field")
    tokens = payload.get("tokens")
    allowed = {"access_token", "refresh_token", "id_token", "account_id"}
    if tokens is not None and (not isinstance(tokens, dict) or set(tokens) - allowed or
                               any(not isinstance(v, str) for v in tokens.values()) or
                               not {"access_token", "refresh_token", "id_token", "account_id"} <= set(tokens)):
        raise ValueError("Codex token object contains unsupported fields")
    if any(not isinstance(payload[k], str) for k in ("auth_mode", "last_refresh") if k in payload):
        raise ValueError("invalid Codex auth metadata")
    if not payload or not (payload.get("tokens") or payload.get("OPENAI_API_KEY")):
        raise ValueError("Codex auth JSON has no credentials")
    return payload


def load_codex_auth(path):
    source = Path(path)
    if source.is_symlink() or not source.is_file():
        raise ValueError("Codex auth input must be a regular non-symlink file")
    if source.stat().st_mode & 0o077:
        raise ValueError("Codex auth input permissions must exclude group and other users")
    return filter_codex_auth(json.loads(source.read_text()))


def validate_report(report, guide_hash, baseline_hash):
    if not isinstance(report, dict) or set(report) != {
            "status", "guide_sha256", "baseline_sha256", "build", "startup", "behavior", "findings"} or report.get("status") not in (
            "PASS", "GUIDE_DEFECT", "ENVIRONMENT_BLOCKED", "PARTIAL"):
        return False
    if report.get("guide_sha256") != guide_hash or report.get("baseline_sha256") != baseline_hash:
        return False
    recovered_setup_failure = False
    for key in ("build", "startup", "behavior"):
        value = report.get(key)
        if not isinstance(value, dict) or set(value) != {"status", "commands"} or \
                value.get("status") not in ("PASS", "FAIL", "BLOCKED", "NOT_RUN"):
            return False
        commands = value.get("commands")
        if not isinstance(commands, list):
            return False
        if value["status"] == "PASS" and not commands:
            return False
        for item in commands:
            if (not isinstance(item, dict) or set(item) != {"command", "exit_code", "output"} or
                    not isinstance(item.get("command"), str) or not item["command"].strip() or
                    not isinstance(item.get("exit_code"), int) or isinstance(item.get("exit_code"), bool) or
                    not isinstance(item.get("output"), str)):
                return False
        if value["status"] == "PASS":
            # Keep truthful setup history: a recovered download failure is not
            # the final verification result. Terminal checks must still pass.
            terminal = commands[-1]
            if terminal["exit_code"] != 0 or not terminal["output"].strip():
                return False
            recovered_setup_failure |= any(item["exit_code"] != 0 for item in commands[:-1])
    findings = report.get("findings")
    if not isinstance(findings, list):
        return False
    for finding in findings:
        if not isinstance(finding, dict) or set(finding) != FINDING_FIELDS or any(not isinstance(finding.get(k), str) or not finding[k].strip()
                                                for k in ("step", "file", "expected", "actual", "evidence")):
            return False
    if report["status"] in ("GUIDE_DEFECT", "ENVIRONMENT_BLOCKED") and not findings:
        return False
    if recovered_setup_failure and not findings:
        return False
    return True


def feedback(report):
    status = report.get("status") if isinstance(report, dict) else "ENVIRONMENT_BLOCKED"
    mapping = {
        "GUIDE_DEFECT": ("guide_defect", "Author edits guide, then start a new clean attempt."),
        "ENVIRONMENT_BLOCKED": ("environment", "Fix infrastructure; do not rewrite the guide."),
        "PASS": ("pass", "Run independent API verification."),
        "PARTIAL": ("investigate", "Investigate incomplete checks before deciding next step."),
    }
    category, action = mapping.get(status, mapping["PARTIAL"])
    findings = report.get("findings", []) if isinstance(report, dict) else []
    if isinstance(report, dict) and report.get("runner_error"):
        findings = [{"step": "runner", "file": "scripts/teaching_pipeline/runner.py",
                     "expected": "attempt completes and emits a valid report",
                     "actual": str(report["runner_error"])[:400],
                     "evidence": str(report.get("evidence", "See runner result/log."))[:400]}]
    return {"category": category, "findings": findings, "next_action": action}


def report_schema():
    command_schema = {
        "type": "object", "required": ["command", "exit_code", "output"],
        "properties": {"command": {"type": "string"}, "exit_code": {"type": "integer"},
                       "output": {"type": "string"}}, "additionalProperties": False,
    }
    check_schema = {
        "type": "object", "required": ["status", "commands"],
        "properties": {"status": {"type": "string", "enum": ["PASS", "FAIL", "BLOCKED", "NOT_RUN"]},
                       "commands": {
                           "type": "array", "items": command_schema,
                           "description": "Ordered truthful command history. The last command is the final verification. Retain earlier failures and describe resolved setup failures in findings. PASS requires the final verification to succeed.",
                       }},
        "additionalProperties": False,
    }
    finding_schema = {
        "type": "object", "required": sorted(FINDING_FIELDS),
        "properties": {name: {"type": "string"} for name in FINDING_FIELDS},
        "additionalProperties": False,
    }
    return {
        "type": "object",
        "required": ["status", "guide_sha256", "baseline_sha256", "build", "startup", "behavior", "findings"],
        "properties": {
            "status": {"type": "string", "enum": ["PASS", "GUIDE_DEFECT", "ENVIRONMENT_BLOCKED", "PARTIAL"]},
            "guide_sha256": {"type": "string"}, "baseline_sha256": {"type": "string"},
            "build": check_schema, "startup": check_schema, "behavior": check_schema,
            "findings": {"type": "array", "items": finding_schema},
        }, "additionalProperties": False,
        # Conditional findings requirements are enforced by validate_report:
        # Codex Structured Outputs does not support allOf/if/then schemas.
    }


def codex_sandbox_args(mode):
    if mode == "container":
        return ["--sandbox", "danger-full-access"]
    if mode == "workspace-write":
        return ["--sandbox", "workspace-write", "--config", "sandbox_workspace_write.network_access=true"]
    raise ValueError("unsupported Codex sandbox mode")


def agent_security_flags(limits=False):
    flags = ["--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
             "--user", "10001:10001"]
    if limits:
        flags += ["--memory", "4g", "--cpus", "2", "--pids-limit", "256"]
    return flags


def add_codex_sandbox_option(parser):
    parser.add_argument("--codex-sandbox", choices=("workspace-write", "container"),
                        default="workspace-write")


def backend_command(engine, model, variant, report_path, codex_sandbox="workspace-write"):
    if engine == "codex":
        command = ["codex", "exec", "--ephemeral", "--ignore-user-config"]
        command += codex_sandbox_args(codex_sandbox)
        command += ["--skip-git-repo-check", "--json", "--output-schema", "/inputs/report-schema.json",
                   "--output-last-message", str(report_path), "-C", "/workspace"]
        if model:
            command += ["--model", model]
        return command
    command = ["opencode", "--standalone", "run", "--agent", "guide-only-rebuilder"]
    if model:
        command += ["--model", model]
    if variant:
        command += ["--variant", variant]
    return command


def codex_auth_payload(auth, api_key=None):
    payload = dict(auth or {})
    if api_key:
        payload["OPENAI_API_KEY"] = api_key
    return json.dumps(payload)


def codex_auth_bootstrap(command):
    return ('set -eu; umask 077; mkdir -p "$CODEX_HOME"; cat > "$CODEX_HOME/auth.json"; '
            'chmod 600 "$CODEX_HOME/auth.json"; exec ' + shlex.join(command))


def codex_container_create_command(base_args, image, codex_command):
    return [*base_args, "-i", "--entrypoint", "/bin/sh", image, "-c",
            codex_auth_bootstrap(codex_command)]


def container_start_command(name, engine):
    command = ["docker", "start", "--attach"]
    if engine == "codex":
        command.append("--interactive")
    return command + [name]


def agent_prompt(attempt_id, guide_hash, baseline_hash):
    return ("Read only /inputs/guide.md, /inputs/agent.md, and /workspace. Follow the instructions. "
            "Attempt identifier: " + attempt_id + ". Guide SHA-256: " + guide_hash +
            ". Baseline identity SHA-256: " + baseline_hash +
            ". Follow /inputs/report-schema.json exactly. Save the structured report to "
            "/workspace/report.json with those exact identities. Do not modify inputs.")


def terminate_timed_out_container(name):
    """Kill the named attempt container, not just its local Docker client."""
    return run(["docker", "rm", "-f", name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def cleanup_resources(owned):
    owner = owned["owner"]
    failures = []
    for container in reversed(owned["containers"]):
        exists = run(["docker", "inspect", container], capture_output=True, text=True)
        if exists.returncode == 0:
            info = json.loads(exists.stdout)[0]
            if (info.get("Config", {}).get("Labels") or {}).get(OWNER_LABEL) != owner:
                failures.append("container ownership changed; refusing cleanup")
                continue
            cleaned = run(["docker", "rm", "-f", container],
                          capture_output=True, text=True)
            if cleaned.returncode:
                failures.append("container cleanup failed")
        elif "no such object" not in (getattr(exists, "stderr", "") or "").lower() and \
                "no such container" not in (getattr(exists, "stderr", "") or "").lower():
            failures.append("container cleanup inspection failed")
    for network in reversed(owned["networks"]):
        exists = run(["docker", "network", "inspect", network], capture_output=True, text=True)
        if exists.returncode == 0:
            info = json.loads(exists.stdout)[0]
            if (info.get("Labels") or {}).get(OWNER_LABEL) != owner:
                failures.append("network ownership changed; refusing cleanup")
                continue
            cleaned = run(["docker", "network", "rm", network],
                          capture_output=True, text=True)
            if cleaned.returncode:
                failures.append("network cleanup failed")
        elif "no such object" not in (getattr(exists, "stderr", "") or "").lower() and \
                "not found" not in (getattr(exists, "stderr", "") or "").lower():
            failures.append("network cleanup inspection failed")
    for volume in reversed(owned.get("volumes", [])):
        exists = run(["docker", "volume", "inspect", volume], capture_output=True, text=True)
        if exists.returncode == 0:
            info = json.loads(exists.stdout)[0]
            if (info.get("Labels") or {}).get(OWNER_LABEL) != owner:
                failures.append("volume ownership changed; refusing cleanup")
                continue
            cleaned = run(["docker", "volume", "rm", volume],
                          capture_output=True, text=True)
            if cleaned.returncode:
                failures.append("volume cleanup failed")
        elif "no such volume" not in (getattr(exists, "stderr", "") or "").lower() and \
                "not found" not in (getattr(exists, "stderr", "") or "").lower():
            failures.append("volume cleanup inspection failed")
    return failures


def create_owned_volume(name, owner):
    run(["docker", "volume", "create", "--label", OWNER_LABEL + "=" + owner, name],
        check=True, capture_output=True, text=True)
    info = json.loads(run(["docker", "volume", "inspect", name], check=True,
                          capture_output=True, text=True).stdout)[0]
    if (info.get("Labels") or {}).get(OWNER_LABEL) != owner:
        raise RuntimeError("Docker volume name belongs to another invocation")


def copy_baseline_to_volume(image, volume, baseline, records):
    verify_script = (
        "import hashlib,json,os,pathlib,stat,sys; "
        "root=pathlib.Path('/workspace'); records=json.loads(sys.argv[1]); "
        "bad=[]; "
        "exec(\"for r in records:\\n p=root.joinpath(*pathlib.PurePosixPath(r['path']).parts)\\n "
        "if p.is_symlink() or not p.is_file(): bad.append(r['path']); continue\\n "
        "h=hashlib.sha256(p.read_bytes()).hexdigest()\\n "
        "m=oct(stat.S_IMODE(p.stat().st_mode))\\n "
        "if h != r['sha256'] or m != r['mode'] or p.stat().st_uid != 10001: bad.append(r['path'])\\n\"); "
        "print('guest-owned baseline files verified:',len(records)); sys.exit(bool(bad))"
    )
    cmd = ["docker", "run", "--rm", "--network", "none", "--read-only",
           "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--user", "10001:10001",
           "--mount", "type=volume,src=" + volume + ",dst=/workspace",
           "-v", str(baseline) + ":/inputs/baseline:ro", "--entrypoint", "/bin/sh", image,
           "-c", "set -e; cp -R --preserve=mode /inputs/baseline/. /workspace/; "
                "python3 -c " + shlex.quote(verify_script) + " " + shlex.quote(json.dumps(records))]
    result = run(cmd, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError("nonroot baseline volume staging failed: " + (result.stdout + result.stderr)[-1000:])


def validate_relative(name):
    p = PurePosixPath(name)
    if p.is_absolute() or not p.parts or any(x in ("", ".", "..") for x in p.parts):
        raise ValueError("unsafe relative path: " + name)
    if any(x in DENY_PARTS or x.lower().startswith(".env") for x in p.parts):
        raise ValueError("protected path: " + name)
    if p.name.lower() in DENY_NAMES or p.suffix.lower() in DENY_EXTS:
        raise ValueError("protected file: " + name)
    if any(SECRET_NAME.search(part) for part in p.parts):
        raise ValueError("potential secret-bearing path: " + name)
    return p


def stage(base, files, dest):
    base = base.resolve(strict=True)
    dest.mkdir(parents=True)
    records = []
    seen = set()
    for name in files:
        p = validate_relative(name)
        normalized = p.as_posix()
        if p.name == "report.json":
            raise ValueError("report.json is reserved for attempt evidence")
        if normalized in seen:
            raise ValueError("duplicate allowlist entry: " + normalized)
        seen.add(normalized)
        src = base.joinpath(*p.parts)
        if any(base.joinpath(*p.parts[:index]).is_symlink() for index in range(1, len(p.parts) + 1)):
            raise ValueError("symlink is not allowed: " + normalized)
        real = src.resolve(strict=True)
        if not real.is_relative_to(base) or not real.is_file():
            raise ValueError("not a contained regular file: " + normalized)
        content = real.read_bytes()
        if b"\x00" in content or b"-----BEGIN " in content or SECRET_VALUE.search(content):
            raise ValueError("binary, private-key, or likely secret content rejected: " + normalized)
        target = dest.joinpath(*p.parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(real, target)
        mode = src.stat().st_mode & 0o777
        target.chmod(mode & 0o777)
        records.append({"path": normalized, "sha256": digest(target), "mode": oct(target.stat().st_mode & 0o777)})
    if not records:
        raise ValueError("baseline allowlist must not be empty")
    return records, hashlib.sha256(json.dumps(records, sort_keys=True).encode()).hexdigest()


def clean_domains(domains):
    out = []
    for raw in domains:
        name = raw.lower().rstrip(".")
        if not name or "*" in name or "/" in name or ":" in name or name.startswith("."):
            raise ValueError("egress entries must be exact DNS names")
        if not re.fullmatch(r"[a-z0-9.-]+", name) or ".." in name:
            raise ValueError("invalid egress DNS name")
        try:
            ipaddress.ip_address(name)
        except ValueError:
            pass
        else:
            raise ValueError("egress allowlist entries must be DNS names, not IP literals")
        out.append(name)
    if not out or len(set(out)) != len(out):
        raise ValueError("explicit, unique egress domains required")
    return sorted(out)


def evaluate(process_code, report, guide_hash, baseline_hash):
    if process_code != 0 or not isinstance(report, dict):
        return "ENVIRONMENT_BLOCKED"
    if not validate_report(report, guide_hash, baseline_hash):
        return "ENVIRONMENT_BLOCKED"
    if report["status"] == "PASS" and all(report[k]["status"] == "PASS" for k in ("build", "startup", "behavior")):
        return "PASS"
    if report["status"] == "PASS":
        return "PARTIAL"
    return report["status"]


def run(command, **kwargs):
    kwargs.setdefault("check", False)
    return subprocess.run(command, **kwargs)


def create_isolated_network(name, owner):
    if run(["docker", "network", "inspect", name], stdout=subprocess.DEVNULL,
           stderr=subprocess.DEVNULL).returncode == 0:
        raise RuntimeError("refusing to reuse existing network: " + name)
    run(["docker", "network", "create", "--driver", "bridge", "--internal",
         "--label", OWNER_LABEL + "=" + owner,
         "--opt", "com.docker.network.bridge.gateway_mode_ipv4=isolated",
         "--opt", "com.docker.network.bridge.gateway_mode_ipv6=isolated", name],
        check=True, capture_output=True)
    try:
        inspected = run(["docker", "network", "inspect", name], check=True, capture_output=True, text=True)
        config = json.loads(inspected.stdout)[0]
        options = config.get("Options") or {}
        required = {
            "com.docker.network.bridge.gateway_mode_ipv4": "isolated",
            "com.docker.network.bridge.gateway_mode_ipv6": "isolated",
        }
        if (config.get("Labels") or {}).get(OWNER_LABEL) == owner and \
                config.get("Internal") and not config.get("EnableIPv6") and all(
                options.get(key) == value for key, value in required.items()):
            return config
        raise RuntimeError("Docker daemon did not enforce isolated IPv4/IPv6 gateway modes")
    except Exception:
        check = run(["docker", "network", "inspect", name], capture_output=True, text=True)
        if check.returncode == 0:
            info = json.loads(check.stdout)[0]
            if (info.get("Labels") or {}).get(OWNER_LABEL) == owner:
                run(["docker", "network", "rm", name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        raise


def verify_image(image):
    if not re.fullmatch(r"teaching-guide-runner:[A-Za-z0-9_.-]{1,100}", image):
        raise ValueError("image tag must be unique and use teaching-guide-runner:<tag>")
    inspected = run(["docker", "image", "inspect", image], capture_output=True, text=True)
    if inspected.returncode:
        raise ValueError("runner image does not exist: " + image)
    metadata = json.loads(inspected.stdout)[0]
    if (metadata.get("Config", {}).get("Labels") or {}).get(IMAGE_LABEL) != "true":
        raise ValueError("refusing to use an image not labeled as created by this runner")


def build_image(image):
    if run(["docker", "image", "inspect", image], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
        raise ValueError("refusing to overwrite existing image tag: " + image)
    return run(["docker", "build", "--label", IMAGE_LABEL + "=true", "-t", image, str(ROOT)]).returncode


def assert_smoke_container_config(info, network, allowed_binds, owner=None):
    config = info.get("Config", {})
    host = info.get("HostConfig", {})
    if owner is not None and (config.get("Labels") or {}).get(OWNER_LABEL) != owner:
        raise RuntimeError("container is not owned by this runner invocation")
    if config.get("User") != "10001:10001":
        raise RuntimeError("smoke guest is not UID/GID 10001")
    if host.get("Privileged") or not host.get("ReadonlyRootfs"):
        raise RuntimeError("smoke guest is privileged or has a writable root filesystem")
    if "ALL" not in (host.get("CapDrop") or []) or host.get("CapAdd"):
        raise RuntimeError("smoke guest did not drop all capabilities")
    if not any("no-new-privileges" in value for value in (host.get("SecurityOpt") or [])):
        raise RuntimeError("smoke guest lacks no-new-privileges")
    if host.get("PortBindings") or host.get("NetworkMode") != network:
        raise RuntimeError("smoke guest exposes host ports or uses the wrong network")
    mounts = info.get("Mounts") or []
    sources = {str(Path(mount.get("Source")).resolve()) for mount in mounts
               if mount.get("Type") == "bind" and mount.get("Source")}
    if sources != {str(Path(source).resolve()) for source in allowed_binds}:
        raise RuntimeError("smoke guest has an unexpected host bind mount")
    if any(mount.get("RW") for mount in mounts if mount.get("Type") == "bind"):
        raise RuntimeError("smoke guest has a writable host bind mount")
    if any("/var/run/docker.sock" in (mount.get("Source") or "") for mount in mounts):
        raise RuntimeError("Docker socket mounted into smoke guest")
    networks = info.get("NetworkSettings", {}).get("Networks", {})
    if set(networks) != {network}:
        raise RuntimeError("smoke guest has unexpected network attachments")


def assert_smoke_proxy_config(info, networks, owner=None):
    config, host = info.get("Config", {}), info.get("HostConfig", {})
    if owner is not None and (config.get("Labels") or {}).get(OWNER_LABEL) != owner:
        raise RuntimeError("proxy is not owned by this runner invocation")
    if config.get("User") != "10001:10001" or host.get("Privileged") or not host.get("ReadonlyRootfs"):
        raise RuntimeError("smoke proxy is not a nonroot read-only container")
    if "ALL" not in (host.get("CapDrop") or []) or host.get("CapAdd") or not any(
            "no-new-privileges" in item for item in (host.get("SecurityOpt") or [])):
        raise RuntimeError("smoke proxy lacks required hardening")
    if host.get("PortBindings") or any(m.get("Type") == "bind" for m in info.get("Mounts") or []):
        raise RuntimeError("smoke proxy exposes host ports or mounts")
    attached = info.get("NetworkSettings", {}).get("Networks", {})
    if set(attached) != set(networks):
        raise RuntimeError("smoke proxy network attachments differ from approved dual-network path")


def run_smoke_checks(args):
    verify_image(args.image)
    suffix = uuid.uuid4().hex[:12]
    network, egress = "tgr-smoke-net-" + suffix, "tgr-smoke-eg-" + suffix
    guest, proxy = "tgr-smoke-agent-" + suffix, "tgr-smoke-proxy-" + suffix
    volume = "tgr-smoke-workspace-" + suffix
    owned = {"owner": suffix, "networks": [], "containers": [], "volumes": []}
    host_tmp = tempfile.TemporaryDirectory(prefix="teaching-runner-smoke-")
    fixture = Path(host_tmp.name)
    (fixture / "baseline").mkdir()
    (fixture / "baseline" / "mvnw").write_text("#!/bin/sh\nexit 0\n")
    (fixture / "baseline" / "mvnw").chmod(0o755)
    (fixture / "guide").mkdir()
    (fixture / "guide" / "guide.md").write_text("smoke-only fixture\n")
    (fixture / "guide" / "guide.md").chmod(0o444)
    fixture_records = [{"path": "mvnw", "sha256": digest(fixture / "baseline" / "mvnw"),
                        "mode": oct((fixture / "baseline" / "mvnw").stat().st_mode & 0o777)}]
    script = r'''
set -eu
umask 077
mkdir -p "$CODEX_HOME"
cat > "$CODEX_HOME/auth.json"
chmod 600 "$CODEX_HOME/auth.json"
test "$(stat -c %a "$CODEX_HOME/auth.json")" = 600
test "$(stat -c %u "$CODEX_HOME/auth.json")" = 10001
grep -q fake-smoke "$CODEX_HOME/auth.json"
test -x /workspace/mvnw
test "$(stat -c %a /workspace/mvnw)" = 755
test "$(stat -c %u /workspace/mvnw)" = 10001
test -w /workspace
touch /workspace/guest-owned
test "$(stat -c %u /workspace/guest-owned)" = 10001
if printf 'bad\n' >> /inputs/guide/guide.md 2>/dev/null; then exit 31; fi
python3 - <<'PY'
import errno, socket, sys
targets = TARGETS
for ip in targets:
    s = socket.socket()
    s.settimeout(2)
    try:
        s.connect((ip, 443))
        print("unexpected direct connection to", ip)
        sys.exit(32)
    except OSError as exc:
        if exc.errno not in (errno.ENETUNREACH, errno.EHOSTUNREACH, errno.ETIMEDOUT):
            print("unexpected route result", ip, exc.errno)
            sys.exit(33)
    finally:
        s.close()
print("direct public and host/private routes blocked")
PY
echo "guest-owned workspace, executable baseline copy, read-only guide, and fake auth mode 0600 verified"
curl --fail --silent --show-error --max-time 20 --proxy "$HTTPS_PROXY" \
  --output /dev/null https://repo.maven.apache.org/maven2/
python3 - <<'PY'
import socket, sys
for target in ("example.com:443", "127.0.0.1:443"):
    s = socket.create_connection((PROXY_HOST, 3128), timeout=3)
    s.sendall(("CONNECT " + target + " HTTP/1.1\r\nHost: " + target + "\r\n\r\n").encode())
    response = s.recv(256).decode("latin1")
    s.close()
    if not response.startswith("HTTP/1.1 403"):
        print("forbidden proxy target was not denied:", target, response[:80])
        sys.exit(34)
print("forbidden and private proxy targets denied")
PY
if [ "$ENGINE" = codex ]; then codex --version; else opencode --version; fi
echo "smoke checks passed"
'''
    bridge = json.loads(run(["docker", "network", "inspect", "bridge"], check=True,
                            capture_output=True, text=True).stdout)[0]
    targets = [entry.get("Gateway") for entry in bridge.get("IPAM", {}).get("Config", [])]
    targets += ["1.1.1.1", "192.168.65.254", "169.254.169.254", "10.0.0.1"]
    targets = sorted({target for target in targets if target})
    script = script.replace("TARGETS", repr(targets)).replace("PROXY_HOST", repr(proxy))
    script = script.replace('"$ENGINE"', '"' + args.engine + '"')
    if args.engine == "codex":
        script = script.replace("codex --version", "codex --version")
    try:
        if run(["docker", "network", "inspect", network], stdout=subprocess.DEVNULL,
               stderr=subprocess.DEVNULL).returncode == 0:
            raise RuntimeError("smoke network name already exists")
        create_isolated_network(network, suffix)
        owned["networks"].append(network)
        if run(["docker", "network", "inspect", egress], stdout=subprocess.DEVNULL,
               stderr=subprocess.DEVNULL).returncode == 0:
            raise RuntimeError("smoke egress network name already exists")
        run(["docker", "network", "create", "--label", OWNER_LABEL + "=" + suffix,
             egress], check=True, capture_output=True)
        owned["networks"].append(egress)
        if run(["docker", "volume", "inspect", volume], stdout=subprocess.DEVNULL,
               stderr=subprocess.DEVNULL).returncode == 0:
            raise RuntimeError("smoke volume name already exists")
        create_owned_volume(volume, suffix)
        owned["volumes"].append(volume)
        copy_baseline_to_volume(args.image, volume, fixture / "baseline", fixture_records)
        for name in (guest, proxy):
            if run(["docker", "inspect", name], stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL).returncode == 0:
                raise RuntimeError("smoke resource name already exists")
        run(["docker", "run", "-d", "--name", proxy, "--label", OWNER_LABEL + "=" + suffix,
             "--network", egress, "--read-only",
             "--tmpfs", "/tmp:rw,exec,nosuid,nodev,uid=10001,gid=10001", "--cap-drop", "ALL",
             "--security-opt", "no-new-privileges", "--entrypoint", "python3", args.image,
             "/opt/runner/proxy.py", "repo.maven.apache.org"], check=True, capture_output=True)
        owned["containers"].append(proxy)
        run(["docker", "network", "connect", network, proxy], check=True, capture_output=True)
        proxy_info = json.loads(run(["docker", "inspect", proxy], check=True,
                                    capture_output=True, text=True).stdout)[0]
        assert_smoke_proxy_config(proxy_info, [network, egress], suffix)
        cmd = ["docker", "run", "--name", guest, "--label", OWNER_LABEL + "=" + suffix,
               "--network", network,
               *agent_security_flags(),
               "--tmpfs", "/tmp:rw,exec,nosuid,nodev,uid=10001,gid=10001",
               "--tmpfs", "/home/runner:rw,exec,nosuid,nodev,uid=10001,gid=10001",
               "--mount", "type=volume,src=" + volume + ",dst=/workspace",
               "-v", str(fixture / "guide") + ":/inputs/guide:ro",
               "-e", "HOME=/home/runner", "-e", "CODEX_HOME=/home/runner/.codex",
               "-e", "HTTPS_PROXY=http://" + proxy + ":3128", "-e", "PROXY_HOST=" + proxy,
               "-e", "ENGINE=" + args.engine, "--entrypoint", "/bin/sh", "-i", args.image, "-c", script]
        fake_auth = json.dumps({"auth_mode": "fake-smoke", "tokens": {
            "access_token": "not-a-token", "id_token": "not-a-token",
            "refresh_token": "not-a-token", "account_id": "smoke"}})
        result = subprocess.run(cmd, input=fake_auth, capture_output=True, text=True, check=False)
        owned["containers"].append(guest)
        if result.returncode:
            raise RuntimeError("smoke guest check failed: " + redact_secrets(result.stdout + result.stderr,
                                                                              ["not-a-token"])[-2000:])
        info = json.loads(run(["docker", "inspect", guest], check=True, capture_output=True, text=True).stdout)[0]
        assert_smoke_container_config(info, network, [str(fixture / "guide")], suffix)
        exported = fixture / "export"
        exported.mkdir(mode=0o700)
        run(["docker", "cp", guest + ":/workspace/.", str(exported)], check=True,
            capture_output=True, text=True)
        if not (exported / "guest-owned").is_file() or not (exported / "mvnw").stat().st_mode & 0o111:
            raise RuntimeError("private workspace evidence export failed or lost executable mode")
        print(result.stdout.rstrip())
        print("container config verified: UID/GID 10001, CapDrop ALL, no-new-privileges, read-only root, "
              "no ports/sockets/checkout mounts, internal-only guest network")
        if args.engine == "codex" and args.codex_sandbox == "workspace-write":
            sandbox = run(["docker", "run", "--rm", "--network", network, "--read-only",
                           "--tmpfs", "/tmp:rw,exec,nosuid,nodev,uid=10001,gid=10001",
                           "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                           "--user", "10001:10001", "--entrypoint", "bwrap", args.image,
                           "--unshare-all", "--die-with-parent", "--ro-bind", "/", "/", "--proc", "/proc",
                           "--dev", "/dev", "/bin/true"], capture_output=True, text=True)
            if sandbox.returncode:
                raise RuntimeError("Codex workspace-write sandbox preflight failed: " +
                                   (sandbox.stdout + sandbox.stderr).strip())
        return 0
    finally:
        failures = cleanup_resources(owned)
        host_tmp.cleanup()
        if failures:
            raise RuntimeError("; ".join(failures))


def main():
    parser = argparse.ArgumentParser()
    subs = parser.add_subparsers(dest="action", required=True)
    b = subs.add_parser("build-image")
    b.add_argument("--image", required=True, help="unique tag, e.g. teaching-guide-runner:attempt-001")
    sm = subs.add_parser("smoke")
    sm.add_argument("--image", required=True)
    sm.add_argument("--engine", choices=("opencode", "codex"), default="opencode")
    add_codex_sandbox_option(sm)
    clean = subs.add_parser("clean-image")
    clean.add_argument("--image", required=True)
    p = subs.add_parser("attempt")
    p.add_argument("--image", required=True)
    p.add_argument("--manifest", required=True)
    p.add_argument("--baseline", required=True)
    p.add_argument("--guide", required=True)
    p.add_argument("--agent-instructions", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--attempt-id", required=True)
    p.add_argument("--engine", choices=("opencode", "codex"), default="opencode")
    p.add_argument("--model")
    p.add_argument("--provider-key-env")
    p.add_argument("--codex-auth-file")
    add_codex_sandbox_option(p)
    p.add_argument("--timeout-seconds", type=int, default=3600)
    p.add_argument("--with-postgres", action="store_true")
    args = parser.parse_args()
    if args.action == "build-image":
        try:
            return build_image(args.image)
        except Exception as exc:
            parser.error(str(exc))
    if args.action == "clean-image":
        try:
            verify_image(args.image)
            return run(["docker", "image", "rm", args.image]).returncode
        except Exception as exc:
            parser.error(str(exc))
    if args.action == "smoke":
        if args.engine != "codex" and args.codex_sandbox != "workspace-write":
            parser.error("--codex-sandbox applies only to Codex")
        try:
            return run_smoke_checks(args)
        except Exception as exc:
            print("SMOKE BLOCKED: " + str(exc), file=sys.stderr)
            return 1

    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", args.attempt_id):
        parser.error("invalid attempt ID")
    try:
        verify_image(args.image)
    except Exception as exc:
        parser.error(str(exc))
    if args.engine == "opencode" and not args.model:
        parser.error("--model is required for OpenCode")
    if args.model is not None and not args.model.strip():
        parser.error("--model cannot be empty")
    if args.engine == "codex" and not args.codex_auth_file and not args.provider_key_env:
        parser.error("Codex requires --codex-auth-file or --provider-key-env")
    if args.engine == "opencode" and args.codex_auth_file:
        parser.error("--codex-auth-file is only valid with --engine codex")
    if args.engine == "opencode" and args.codex_sandbox != "workspace-write":
        parser.error("--codex-sandbox applies only to Codex")
    if args.codex_auth_file and args.provider_key_env:
        parser.error("choose one Codex credential input, not both --codex-auth-file and --provider-key-env")
    if args.provider_key_env and (not re.fullmatch(r"[A-Z][A-Z0-9_]{0,63}", args.provider_key_env) or args.provider_key_env in {
            "HOME", "PATH", "DOCKER_HOST", "HTTP_PROXY", "HTTPS_PROXY"}):
        parser.error("provider key environment name must be a dedicated uppercase variable name")
    if args.timeout_seconds < 1 or args.timeout_seconds > 86400:
        parser.error("timeout must be 1..86400 seconds")
    key = os.environ.get(args.provider_key_env) if args.provider_key_env else None
    if args.provider_key_env and not key:
        parser.error("named provider-key environment variable must be set")
    auth = None
    if args.codex_auth_file:
        try:
            auth = load_codex_auth(args.codex_auth_file)
        except Exception:
            parser.error("Codex auth file is unreadable or contains unsupported credential data")
    if args.engine == "codex" and not (auth or key):
        parser.error("Codex credential input is empty")
    out = Path(args.output).absolute()
    out.mkdir(parents=True, exist_ok=False)
    out.chmod(0o700)
    started = time.time()
    suffix = uuid.uuid4().hex[:12]
    net, egress_net = "tgr-in-" + suffix, "tgr-eg-" + suffix
    proxy, agent, db = "tgr-proxy-" + suffix, "tgr-agent-" + suffix, "tgr-db-" + suffix
    owned = {"owner": suffix, "networks": [], "containers": [], "volumes": []}
    result = {"attempt_id": args.attempt_id, "status": "ENVIRONMENT_BLOCKED", "started": started}
    report = None
    try:
        inp = out / "inputs"
        base_dest = inp / "baseline"
        guide_input, instructions_input = Path(args.guide), Path(args.agent_instructions)
        if guide_input.is_symlink() or instructions_input.is_symlink():
            raise ValueError("guide and instructions must not be symlinks")
        guide = guide_input.resolve(strict=True)
        instructions = instructions_input.resolve(strict=True)
        manifest = json.loads(Path(args.manifest).read_text())
        files, base_hash = stage(Path(args.baseline), manifest["baseline_files"], base_dest)
        domains = clean_domains(manifest["allowed_egress_domains"])
        guide_dest, agent_dest = inp / "guide.md", inp / "agent.md"
        inp.mkdir(exist_ok=True)
        shutil.copyfile(guide, guide_dest)
        shutil.copyfile(instructions, agent_dest)
        guide_hash = digest(guide_dest)
        for f in (guide_dest, agent_dest):
            f.chmod(0o444)
        agent_hash = digest(agent_dest)
        schema_path = inp / "report-schema.json"
        schema_path.write_text(json.dumps(report_schema()))
        schema_path.chmod(0o444)
        workspace = out / "workspace"
        workspace.mkdir(mode=0o700)
        workspace_volume, cache_volume = "tgr-work-" + suffix, "tgr-m2-" + suffix
        for volume in (workspace_volume, cache_volume):
            if run(["docker", "volume", "inspect", volume], stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL).returncode == 0:
                raise RuntimeError("attempt volume name is already in use")
            create_owned_volume(volume, suffix)
            owned["volumes"].append(volume)
        copy_baseline_to_volume(args.image, workspace_volume, base_dest, files)
        if run(["docker", "network", "inspect", net], stdout=subprocess.DEVNULL,
               stderr=subprocess.DEVNULL).returncode == 0:
            raise RuntimeError("attempt network name is already in use")
        create_isolated_network(net, suffix)
        owned["networks"].append(net)
        if run(["docker", "network", "inspect", egress_net], stdout=subprocess.DEVNULL,
               stderr=subprocess.DEVNULL).returncode == 0:
            raise RuntimeError("egress network name is already in use")
        run(["docker", "network", "create", "--label", OWNER_LABEL + "=" + suffix,
             egress_net], check=True, capture_output=True)
        owned["networks"].append(egress_net)
        smoke = run([sys.executable, str(ROOT / "runner.py"), "smoke", "--image", args.image,
                     "--engine", args.engine, "--codex-sandbox", args.codex_sandbox],
                    capture_output=True, text=True)
        if smoke.returncode:
            raise RuntimeError("isolated-network smoke failed: " + (smoke.stdout + smoke.stderr)[-2000:])
        result["network_smoke"] = (smoke.stdout + smoke.stderr).strip()
        run(["docker", "run", "-d", "--name", proxy, "--label", OWNER_LABEL + "=" + suffix,
             "--network", egress_net, "--read-only",
             "--tmpfs", "/tmp:rw,exec,nosuid,nodev,uid=10001,gid=10001", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
             "--entrypoint", "python3", args.image, "/opt/runner/proxy.py",
             *domains], check=True, capture_output=True)
        owned["containers"].append(proxy)
        run(["docker", "network", "connect", net, proxy], check=True, capture_output=True)
        db_url = ""
        if args.with_postgres:
            db_name = "tgr-db-" + suffix
            run(["docker", "run", "-d", "--name", db, "--label", OWNER_LABEL + "=" + suffix,
                 "--network", net, "--network-alias", "attempt-db",
                  "--read-only", "--user", "70:70", "--tmpfs", "/var/lib/postgresql/data:rw,nosuid,nodev,uid=70,gid=70",
                  "--tmpfs", "/var/run/postgresql:rw,nosuid,nodev,uid=70,gid=70",
                 "--cap-drop", "ALL",
                  "--security-opt", "no-new-privileges", "-e", "POSTGRES_PASSWORD=attempt-only",
                  "-e", "POSTGRES_USER=attempt", "-e", "POSTGRES_DB=attempt", "postgres:16-alpine"],
                check=True, capture_output=True)
            owned["containers"].append(db)
            deadline = time.monotonic() + 60
            ready = False
            while time.monotonic() < deadline:
                probe_db = run(["docker", "exec", db, "pg_isready", "-U", "attempt", "-d", "attempt"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if probe_db.returncode == 0:
                    ready = True
                    break
                time.sleep(1)
            if not ready:
                raise RuntimeError("attempt PostgreSQL did not become ready within 60 seconds")
            db_url = "jdbc:postgresql://attempt-db:5432/attempt"
        if run(["docker", "inspect", agent], stdout=subprocess.DEVNULL,
               stderr=subprocess.DEVNULL).returncode == 0:
            raise RuntimeError("agent container name is already in use")
        # A private config prevents host config discovery; only supplied agent instructions are input.
        config = out / "config"
        (config / "opencode").mkdir(parents=True)
        permissions = [
            {"action": "*", "resource": "*", "effect": "deny"},
            {"action": "read", "resource": "/workspace/**", "effect": "allow"},
            {"action": "read", "resource": "/inputs/**", "effect": "allow"},
            {"action": "glob", "resource": "/workspace/**", "effect": "allow"},
            {"action": "grep", "resource": "/workspace/**", "effect": "allow"},
            {"action": "edit", "resource": "/workspace/**", "effect": "allow"},
            {"action": "shell", "resource": "*", "effect": "allow"},
        ]
        model_name, separator, variant = (args.model or "").partition("#")
        (config / "opencode" / "opencode.json").write_text(json.dumps({
            "model": args.model,
            "default_agent": "guide-only-rebuilder",
            "agents": {"guide-only-rebuilder": {
                "description": "Independent reconstruction following only the supplied guide and baseline",
                "mode": "primary",
                "system": instructions.read_text(),
                "permissions": permissions,
            }},
        }))
        (config / "opencode" / "opencode.json").chmod(0o444)
        command = ["docker", "create", "--name", agent, "--label", OWNER_LABEL + "=" + suffix,
                   "--network", net,
                   *agent_security_flags(limits=True),
                   "--tmpfs", "/tmp:rw,exec,nosuid,nodev,uid=10001,gid=10001",
                   "--tmpfs", "/home/runner:rw,exec,nosuid,nodev,uid=10001,gid=10001",
                   "-e", "HOME=/home/runner", "-e", "XDG_CONFIG_HOME=/tmp/config",
                   "-e", "CODEX_HOME=/home/runner/.codex",
                    "-e", "HTTP_PROXY=http://tgr-proxy-" + suffix + ":3128", "-e", "HTTPS_PROXY=http://tgr-proxy-" + suffix + ":3128",
                    "-e", "NO_PROXY=localhost,127.0.0.1,attempt-db",
                     "-e", "JAVA_TOOL_OPTIONS=-Dhttp.proxyHost=tgr-proxy-" + suffix +
                     " -Dhttp.proxyPort=3128 -Dhttps.proxyHost=tgr-proxy-" + suffix +
                     " -Dhttps.proxyPort=3128 -Dhttp.nonProxyHosts=localhost|127.*|attempt-db",
                     ]
        if key and args.engine == "opencode":
            command += ["-e", args.provider_key_env]
        if db_url:
            command += ["-e", "ATTEMPT_DB_URL=" + db_url, "-e", "ATTEMPT_DB_USER=attempt",
                        "-e", "ATTEMPT_DB_PASSWORD=attempt-only"]
        command += ["--mount", "type=volume,src=" + workspace_volume + ",dst=/workspace",
                     "--mount", "type=volume,src=" + cache_volume + ",dst=/home/runner/.m2",
                     "-v", str(guide_dest) + ":/inputs/guide.md:ro",
                     "-v", str(agent_dest) + ":/inputs/agent.md:ro",
                     "-v", str(schema_path) + ":/inputs/report-schema.json:ro",
                     "-v", str(config) + ":/tmp/config:ro"]
        prompt = agent_prompt(args.attempt_id, guide_hash, base_hash)
        if args.engine == "opencode":
            command += [args.image, "--standalone", "run", "--agent", "guide-only-rebuilder", "--model", model_name,
                        "--format", "json", prompt]
            if separator and variant:
                variant_index = command.index("--format")
                command[variant_index:variant_index] = ["--variant", variant]
        else:
            payload = auth or {}
            codex_cmd = backend_command("codex", args.model, None, "/workspace/report.json",
                                        codex_sandbox=args.codex_sandbox)
            codex_cmd += [prompt]
            command = codex_container_create_command(command, args.image, codex_cmd)
        # Establish the container and inspect its enforced boundary before any agent process starts.
        create = run(command, capture_output=True, text=True)
        if create.returncode:
            raise RuntimeError("Docker refused to create the isolated agent container")
        owned["containers"].append(agent)
        info = json.loads(run(["docker", "inspect", agent], check=True,
                              capture_output=True, text=True).stdout)[0]
        assert_smoke_container_config(info, net, [str(guide_dest), str(agent_dest),
                                                    str(schema_path), str(config)], suffix)
        start_command = container_start_command(agent, args.engine)
        proc = subprocess.Popen(start_command, stdin=subprocess.PIPE if args.engine == "codex" else subprocess.DEVNULL,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        try:
            input_payload = codex_auth_payload(payload, key if not auth else None) if args.engine == "codex" else None
            output, _ = proc.communicate(input=input_payload, timeout=args.timeout_seconds)
        except subprocess.TimeoutExpired:
            proc.kill()
            output, _ = proc.communicate()
            terminate_timed_out_container(agent)
            result["timeout"] = True
        secrets = [key] if key else []
        if auth:
            secrets.extend(v for v in _secret_strings(auth))
        safe_output = redact_secrets(output, secrets)
        (out / (args.engine + ".log")).write_text(safe_output)
        (out / (args.engine + ".log")).chmod(0o600)
        if result.get("timeout"):
            result["runner_error"] = "attempt timed out; agent container was stopped"
            result["evidence"] = "timeout_seconds=" + str(args.timeout_seconds)
        else:
            copied = run(["docker", "cp", agent + ":/workspace/.", str(workspace)],
                         capture_output=True, text=True)
            if copied.returncode:
                raise RuntimeError("could not export isolated workspace evidence")
            for path in workspace.rglob("*"):
                if path.is_symlink():
                    path.unlink()
            report_path = workspace / "report.json"
            if report_path.is_file():
                try:
                    report = json.loads(report_path.read_text())
                except (OSError, json.JSONDecodeError):
                    report = None
                if report is not None:
                    for secret in secrets:
                        report = redact(report, secret)
                    report_path.write_text(json.dumps(report, indent=2) + "\n")
                    report_path.chmod(0o600)
            if report is None:
                result["runner_error"] = "agent did not produce a readable structured report"
                result["evidence"] = "expected /workspace/report.json"
            elif not validate_report(report, guide_hash, base_hash):
                result["runner_error"] = "agent report failed strict schema or artifact-identity validation"
                result["evidence"] = "report schema and guide/baseline SHA-256 checks"
            elif proc.returncode != 0:
                result["runner_error"] = "agent process exited unsuccessfully"
                result["evidence"] = "process_exit=" + str(proc.returncode)
        status = evaluate(proc.returncode if not result.get("timeout") else 124,
                          report if result.get("runner_error") is None else None,
                          guide_hash, base_hash)
        result.update({"status": status, "process_exit": proc.returncode,
                       "report": report, "guide_sha256": guide_hash, "baseline_sha256": base_hash,
                       "baseline_files": files, "agent_sha256": agent_hash, "allowed_egress_domains": domains,
                       "isolation": "Docker internal bridge with verified isolated IPv4/IPv6 gateway modes, IPv6 disabled, and separate exact-domain proxy",
                        "workspace": str(workspace), "log": args.engine + ".log",
                       "note": "PASS is an agent report only; coordinator API verifier must independently check the final collection."})
    except Exception as exc:
        error = redact_secrets(str(exc), ([key] if key else []) + (_secret_strings(auth) if auth else []))
        result.update({"status": "ENVIRONMENT_BLOCKED", "runner_error": error[:1000],
                       "evidence": "runner infrastructure phase"})
    finally:
        cleanup_failures = cleanup_resources(owned)
        result["cleanup"] = "removed invocation-owned containers, networks, and volumes"
        if cleanup_failures:
            result["cleanup"] = cleanup_failures
            result["status"] = "ENVIRONMENT_BLOCKED"
            result["runner_error"] = "invocation-owned resources could not all be cleaned up"
            result["evidence"] = "; ".join(cleanup_failures)
        feedback_source = dict(report) if isinstance(report, dict) else {}
        feedback_source["status"] = result["status"]
        feedback_source["runner_error"] = result.get("runner_error")
        feedback_source["evidence"] = result.get("evidence", "See sanitized result and engine log.")
        (out / "feedback.json").write_text(json.dumps(feedback(feedback_source), indent=2) + "\n")
        result["finished"] = time.time()
        (out / "result.json").write_text(json.dumps(result, indent=2) + "\n")
        (out / "result.json").chmod(0o600)
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
