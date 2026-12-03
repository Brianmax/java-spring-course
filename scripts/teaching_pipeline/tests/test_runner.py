import importlib.util
import argparse
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("runner", HERE / "runner.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
api_spec = importlib.util.spec_from_file_location("verify_api", HERE / "verify_api.py")
verify_api = importlib.util.module_from_spec(api_spec)
api_spec.loader.exec_module(verify_api)


class StageTests(unittest.TestCase):
    def test_allowlist_records_uncommitted_contents_and_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base, dest = root / "base", root / "out"
            base.mkdir()
            (base / "pom.xml").write_text("starter changed locally")
            records, identity = runner.stage(base, ["pom.xml"], dest)
            self.assertEqual(records[0]["sha256"], runner.digest(dest / "pom.xml"))
            self.assertEqual(len(identity), 64)

    def test_staging_preserves_executable_bit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base, dest = root / "base", root / "out"
            base.mkdir()
            script = base / "mvnw"
            script.write_text("#!/bin/sh\n")
            script.chmod(0o755)
            records, _ = runner.stage(base, ["mvnw"], dest)
            self.assertTrue((dest / "mvnw").stat().st_mode & 0o111)

    def test_rejects_escape_and_sensitive_paths(self):
        for item in ("../secret", ".git/config", "target/classes/A.class", ".env.prod", "key.pem"):
            with self.subTest(item=item), self.assertRaises(ValueError):
                runner.validate_relative(item)

    def test_rejects_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "real").write_text("x")
            (root / "link").symlink_to(root / "real")
            with self.assertRaises(ValueError):
                runner.stage(root, ["link"], root / "dest")


class PolicyAndResultTests(unittest.TestCase):
    def test_exact_domain_only(self):
        self.assertEqual(runner.clean_domains(["repo.maven.apache.org"]), ["repo.maven.apache.org"])
        for value in ("*", "*.example.com", "localhost:8080", "../x"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                runner.clean_domains([value])

    def test_pass_requires_exit_report_identity_and_three_passes(self):
        report = {"status": "PASS", "guide_sha256": "g", "baseline_sha256": "b"}
        for key in ("build", "startup", "behavior"):
            report[key] = {"status": "PASS", "commands": [{"command": "x", "exit_code": 0, "output": "ok"}]}
        report["findings"] = []
        self.assertEqual(runner.evaluate(0, report, "g", "b"), "PASS")
        self.assertEqual(runner.evaluate(0, report, "wrong", "b"), "ENVIRONMENT_BLOCKED")
        report["behavior"]["status"] = "NOT_RUN"
        self.assertEqual(runner.evaluate(0, report, "g", "b"), "PARTIAL")

    def test_pass_needs_meaningful_success_output(self):
        report = {"status": "PASS", "guide_sha256": "g", "baseline_sha256": "b"}
        for key in ("build", "startup", "behavior"):
            report[key] = {"status": "PASS", "commands": [{"command": "x", "exit_code": 0, "output": "ok"}]}
        report["findings"] = []
        report["behavior"]["commands"][0]["output"] = ""
        self.assertEqual(runner.evaluate(0, report, "g", "b"), "ENVIRONMENT_BLOCKED")
        report["behavior"]["commands"][0]["output"] = "bad"
        report["behavior"]["commands"][0]["exit_code"] = 1
        self.assertEqual(runner.evaluate(0, report, "g", "b"), "ENVIRONMENT_BLOCKED")

    def test_codex_auth_allowlist_and_backend_feedback(self):
        parser = argparse.ArgumentParser()
        runner.add_codex_sandbox_option(parser)
        self.assertEqual(parser.parse_args([]).codex_sandbox, "workspace-write")
        self.assertEqual(parser.parse_args(["--codex-sandbox", "container"]).codex_sandbox, "container")
        auth = {"tokens": {"access_token": "fake-access", "refresh_token": "fake-refresh",
                           "id_token": "fake-id", "account_id": "fake-account"},
                "auth_mode": "chatgpt", "last_refresh": "2026-01-01"}
        self.assertEqual(runner.filter_codex_auth(auth), auth)
        minimal = {"OPENAI_API_KEY": None, "auth_mode": "chatgpt", "last_refresh": "test",
                   "tokens": {"access_token": "a", "refresh_token": "r",
                              "id_token": "i", "account_id": "u"}}
        self.assertEqual(runner.filter_codex_auth(minimal), minimal)
        for invalid in ({}, {"config": {}}, {"tokens": {"unexpected": "fake"}}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                runner.filter_codex_auth(invalid)
        with tempfile.TemporaryDirectory() as tmp:
            secret_file = Path(tmp) / "auth.json"
            secret_file.write_text(json.dumps(auth))
            secret_file.chmod(0o600)
            self.assertEqual(runner.load_codex_auth(secret_file), auth)
            exposed = Path(tmp) / "exposed.json"
            exposed.write_text(json.dumps(auth))
            exposed.chmod(0o644)
            with self.assertRaises(ValueError):
                runner.load_codex_auth(exposed)
        cmd = runner.backend_command("codex", None, None, "/workspace/report.json")
        self.assertIn("--ephemeral", cmd)
        self.assertIn("workspace-write", cmd)
        self.assertIn("sandbox_workspace_write.network_access=true", cmd)
        self.assertNotIn("--resume", cmd)
        container_mode = runner.backend_command("codex", None, None, "/workspace/report.json",
                                                codex_sandbox="container")
        self.assertEqual(container_mode[container_mode.index("--sandbox") + 1], "danger-full-access")
        self.assertNotIn("sandbox_workspace_write.network_access=true", container_mode)
        self.assertEqual(runner.codex_sandbox_args("workspace-write"),
                         ["--sandbox", "workspace-write", "--config",
                          "sandbox_workspace_write.network_access=true"])
        self.assertEqual(runner.codex_sandbox_args("container"),
                         ["--sandbox", "danger-full-access"])
        security = runner.agent_security_flags(limits=True)
        for preserved in ("--read-only", "--cap-drop", "ALL", "--security-opt",
                          "no-new-privileges", "--user", "10001:10001"):
            self.assertIn(preserved, security)
        selected_model = runner.backend_command("codex", "approved/model", None, "/workspace/report.json")
        self.assertEqual(selected_model[selected_model.index("--model") + 1], "approved/model")
        self.assertEqual(runner.feedback({"status": "GUIDE_DEFECT"})["category"], "guide_defect")
        self.assertEqual(runner.feedback({"status": "ENVIRONMENT_BLOCKED"})["category"], "environment")
        self.assertEqual(runner.feedback({"status": "PASS"})["category"], "pass")
        self.assertEqual(runner.feedback({"status": "ENVIRONMENT_BLOCKED",
                                          "runner_error": "report missing"})["findings"][0]["actual"],
                         "report missing")
        self.assertEqual(runner.redact_secrets("token=fake-access", ["fake-access"]),
                         "token=[REDACTED_CREDENTIAL]")
        payload = runner.codex_auth_payload(auth)
        self.assertIn("fake-access", payload)
        bootstrap = runner.codex_auth_bootstrap(["codex", "exec", "--ephemeral"])
        self.assertIn('cat > "$CODEX_HOME/auth.json"', bootstrap)
        self.assertIn("chmod 600", bootstrap)
        self.assertNotIn("fake-access", bootstrap)
        docker_command = runner.codex_container_create_command(
            ["docker", "create", "--read-only", "--mount", "type=volume,src=workspace,dst=/workspace"],
            "runner:test", ["codex", "exec", "prompt"])
        self.assertNotIn("/credential-source", " ".join(docker_command))
        self.assertNotIn("fake-access", " ".join(docker_command))
        self.assertNotIn("auth.json:", " ".join(docker_command))
        self.assertIn("-i", docker_command)
        self.assertIn("--interactive", runner.container_start_command("attempt", "codex"))
        self.assertNotIn("--interactive", runner.container_start_command("attempt", "opencode"))
        prompt = runner.agent_prompt("attempt", "guidehash", "basehash")
        self.assertIn("/workspace/report.json", prompt)
        self.assertIn("/inputs/report-schema.json", prompt)

    def test_report_requires_finding_shape(self):
        report = {"status": "GUIDE_DEFECT", "guide_sha256": "g", "baseline_sha256": "b",
                  "findings": [{"step": "1", "file": "A.java", "expected": "x",
                                "actual": "y", "evidence": "compile failed"}]}
        for key in ("build", "startup", "behavior"):
            report[key] = {"status": "FAIL", "commands": [{"command": "mvn", "exit_code": 1,
                                                             "output": "compile failed"}]}
        self.assertTrue(runner.validate_report(report, "g", "b"))
        report["findings"][0].pop("evidence")
        self.assertFalse(runner.validate_report(report, "g", "b"))

    def test_report_rejects_extra_properties_and_boolean_exit_code(self):
        report = {"status": "PASS", "guide_sha256": "g", "baseline_sha256": "b", "findings": []}
        for key in ("build", "startup", "behavior"):
            report[key] = {"status": "PASS", "commands": [{"command": "mvn", "exit_code": 0, "output": "ok"}]}
        self.assertTrue(runner.validate_report(report, "g", "b"))
        report["build"]["extra"] = True
        self.assertFalse(runner.validate_report(report, "g", "b"))
        del report["build"]["extra"]
        report["startup"]["commands"][0]["exit_code"] = True
        self.assertFalse(runner.validate_report(report, "g", "b"))

    def test_smoke_container_requires_all_isolation_properties(self):
        info = {"Config": {"User": "10001:10001"},
                "HostConfig": {"Privileged": False, "ReadonlyRootfs": True, "CapDrop": ["ALL"],
                               "SecurityOpt": ["no-new-privileges:true"], "PortBindings": None,
                               "NetworkMode": "attempt-net"},
                "Mounts": [{"Type": "bind", "Source": "/tmp/input", "RW": False}],
                "NetworkSettings": {"Networks": {"attempt-net": {}}}}
        runner.assert_smoke_container_config(info, "attempt-net", ["/tmp/input"])
        info["HostConfig"]["Privileged"] = True
        with self.assertRaises(RuntimeError):
            runner.assert_smoke_container_config(info, "attempt-net", ["/tmp/input"])
        info["HostConfig"]["Privileged"] = False
        info["HostConfig"]["CapAdd"] = ["NET_ADMIN"]
        with self.assertRaises(RuntimeError):
            runner.assert_smoke_container_config(info, "attempt-net", ["/tmp/input"])

    def test_report_schema_rejects_extra_properties_at_every_object_level(self):
        schema = runner.report_schema()

        def walk(value):
            if isinstance(value, dict):
                if value.get("type") == "object":
                    self.assertIs(value.get("additionalProperties"), False)
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)

        walk(schema)

    def test_report_schema_uses_supported_structured_output_keywords(self):
        unsupported = {"allOf", "not", "dependentRequired", "dependentSchemas", "if", "then", "else"}

        def walk(value):
            if isinstance(value, dict):
                self.assertFalse(set(value) & unsupported)
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)

        walk(runner.report_schema())
        report = {
            "status": "GUIDE_DEFECT", "guide_sha256": "g", "baseline_sha256": "b",
            "findings": [],
        }
        for stage in ("build", "startup", "behavior"):
            report[stage] = {"status": "NOT_RUN", "commands": []}
        self.assertFalse(runner.validate_report(report, "g", "b"))

    def test_recovered_setup_history_needs_finding_and_successful_terminal_check(self):
        report = {
            "status": "PASS", "guide_sha256": "g", "baseline_sha256": "b", "findings": [],
        }
        for stage in ("build", "startup", "behavior"):
            report[stage] = {
                "status": "PASS",
                "commands": [{"command": "verify", "exit_code": 0, "output": "passed"}],
            }
        report["build"]["commands"].insert(
            0, {"command": "download", "exit_code": 1, "output": "proxy setup required"}
        )
        self.assertFalse(runner.validate_report(report, "g", "b"))
        report["findings"] = [{
            "step": "toolchain setup", "file": "Maven proxy configuration",
            "expected": "dependency downloads work", "actual": "proxy configured and build retried",
            "evidence": "initial download exit 1; final build exit 0",
        }]
        self.assertEqual(runner.evaluate(0, report, "g", "b"), "PASS")
        report["build"]["commands"][-1]["exit_code"] = 1
        self.assertFalse(runner.validate_report(report, "g", "b"))
        report["build"]["commands"][-1]["exit_code"] = 0
        report["build"]["commands"][-1]["output"] = ""
        self.assertFalse(runner.validate_report(report, "g", "b"))

    def test_nonroot_volume_copy_isolated_and_mode_preserving(self):
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "baseline"
            base.mkdir()
            (base / "mvnw").write_text("#!/bin/sh\n")
            (base / "mvnw").chmod(0o755)
            with patch.object(runner, "run", return_value=SimpleNamespace(returncode=0)) as mocked:
                runner.copy_baseline_to_volume("teaching-guide-runner:test", "attempt-work", base,
                                               [{"path": "mvnw", "sha256": "fake", "mode": "0o755"}])
            command = mocked.call_args.args[0]
            self.assertIn("--network", command)
            self.assertEqual(command[command.index("--network") + 1], "none")
            self.assertIn("--user", command)
            self.assertEqual(command[command.index("--user") + 1], "10001:10001")
            self.assertIn("type=volume,src=attempt-work,dst=/workspace", command)
            self.assertTrue(any(arg.endswith(":/inputs/baseline:ro") for arg in command))
            self.assertIn("--preserve=mode", " ".join(command))

    def test_cleanup_only_inspects_owned_resources_and_reports_failures(self):
        from types import SimpleNamespace
        with patch.object(runner, "run", side_effect=[
                SimpleNamespace(returncode=1, stderr="No such object"),  # owned container is already absent
                SimpleNamespace(returncode=0, stdout=json.dumps([{"Labels": {
                    runner.OWNER_LABEL: "attempt-owner"}}])),  # owned network exists
                SimpleNamespace(returncode=1),  # network cleanup failed
        ]) as mocked:
            failures = runner.cleanup_resources({"owner": "attempt-owner",
                                                 "containers": ["owned-c"], "networks": ["owned-n"]})
        self.assertEqual(failures, ["network cleanup failed"])
        commands = [call.args[0] for call in mocked.call_args_list]
        self.assertEqual(commands, [["docker", "inspect", "owned-c"], ["docker", "network", "inspect", "owned-n"],
                                    ["docker", "network", "rm", "owned-n"]])

    def test_timeout_kills_container_not_only_docker_client(self):
        with patch.object(runner, "run") as mocked:
            runner.terminate_timed_out_container("attempt-owned-agent")
        self.assertEqual(mocked.call_args.args[0], ["docker", "rm", "-f", "attempt-owned-agent"])

    def test_no_report_or_nonzero_is_blocked(self):
        self.assertEqual(runner.evaluate(0, None, "g", "b"), "ENVIRONMENT_BLOCKED")
        self.assertEqual(runner.evaluate(1, {}, "g", "b"), "ENVIRONMENT_BLOCKED")

    def test_proxy_rejects_non_global_dns_resolution(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("proxy", HERE / "proxy.py")
        proxy = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(proxy)
        class FakeSocket:
            def __init__(self):
                self.timeouts = []

            def settimeout(self, value):
                self.timeouts.append(value)

        with patch.object(proxy.socket, "getaddrinfo", return_value=[(2, 1, 6, "", ("127.0.0.1", 0))]):
            self.assertEqual(proxy.vetted_addresses("allowed.example", {"allowed.example"}), [])
        with patch.object(proxy.socket, "getaddrinfo", return_value=[(2, 1, 6, "", ("8.8.8.8", 0))]):
            self.assertEqual(proxy.vetted_addresses("allowed.example", {"allowed.example"}), ["8.8.8.8"])
        with patch.object(proxy.socket, "getaddrinfo", return_value=[(2, 1, 6, "", ("8.8.8.8", 0))]), \
                patch.object(proxy.socket, "create_connection", return_value=FakeSocket()) as connect:
            tunnel = proxy.connect_validated("allowed.example", 443, {"allowed.example"})
            connect.assert_called_once_with(("8.8.8.8", 443), timeout=10)
            self.assertEqual(tunnel.timeouts, [None])

    def test_api_evidence_needs_real_assertions_and_redacts_values(self):
        self.assertTrue(verify_api.successful(0, 1, 0, []))
        self.assertFalse(verify_api.successful(0, 0, 0, []))
        self.assertFalse(verify_api.successful(0, 1, 1, []))
        self.assertFalse(verify_api.successful(0, 1, 0, [{"error": "failed"}]))
        self.assertEqual(verify_api.redact({"body": "key-value"}, ["value"]),
                         {"body": "key-[REDACTED]"})


if __name__ == "__main__":
    unittest.main()
