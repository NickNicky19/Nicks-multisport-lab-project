"""Bounded catalog recovery must not become complete grading by omission."""
from copy import deepcopy
import os
from pathlib import Path
import subprocess
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

from multisport_lab import sdv_production_archive as archive
from multisport_lab import sdv_production_common as common
from multisport_lab import sdv_production_coordinator as engine
from multisport_lab import sdv_production_runner as runner
from multisport_lab.integrity import canonical
from multisport_lab.integrity import IntegrityError, stamp


class RecoveryExecutionTests(unittest.TestCase):
    def execute(self, action, recovery, *, failed=False):
        initial=runner.empty_registry()
        events=[]
        def write(body):
            events.append(("write",deepcopy(body)))
            return deepcopy(body)
        coordinator=SimpleNamespace(registry=deepcopy(initial),refresh=lambda:deepcopy(recovery),
            refresh_metrics={"attempted":1,"recovered":1,"deferred":1,"failed":1,"unchanged":0},
            grading_tasks=lambda:[{"branch":name,"action":"GRADE"} for name in ("ready","deferred","failed")])
        writer=SimpleNamespace(prepare=lambda:deepcopy(initial),write=write)
        def publish(body,*args):
            events.append(("publish",deepcopy(body)))
            return body
        env={"PRODUCTION_PREPARE_HAS_FAILURES":"false","PRODUCTION_PREGAME_RESULT":"failure" if failed else "success",
            "PRODUCTION_GRADE_RESULT":"success","PRODUCTION_CAPTURE_RESULT":"success",
            "PRODUCTION_GRADE_PREPARE_RESULT":"success"}
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/"outputs"
            with patch.object(runner,"authorize_current_run",return_value={"run_id":123,"run_attempt":1}), \
                    patch.object(archive,"GitHubReleaseArchive"),patch.object(runner,"RegistryWriter",return_value=writer), \
                    patch.object(engine,"Coordinator",return_value=coordinator), \
                    patch.object(runner,"reconcile_publication",side_effect=publish), \
                    patch.object(runner,"failure_alert",return_value={"status":"TEST_ONLY"}) as alert, \
                    patch.dict(os.environ,{**env,"GITHUB_OUTPUT":str(output)}):
                report=runner.execute(action,work_root=Path(directory)/"work",policy_version="v2")
                output_text=output.read_text() if output.exists() else ""
                # Also verifies that the factual report is serializable and retained.
                self.assertEqual((Path(directory)/"work/execution-report.json").read_bytes(),canonical(report)+b"\n")
                return report,events,output_text,alert.call_count

    def test_deferred_and_failed_heads_cannot_enter_grade_matrix(self):
        report,events,output,alerts=self.execute("grade-tasks",[
            {"branch":"ready","status":"INDEPENDENTLY_RECOVERED"},
            {"branch":"deferred","status":"RECOVERY_DEFERRED"},
            {"branch":"failed","status":"RECOVERY_FAILED","error":"Archive HTTP 503: exact content-addressed object"}])
        self.assertEqual(report["status"],"GRADING_TASKS_PREPARED_WITH_DEFERRED_RECOVERY")
        self.assertEqual([row["branch"] for row in report["tasks"]],["ready"])
        self.assertEqual(report["unrecovered_shards"],["failed"])
        self.assertEqual(report["deferred_recovery_shards"],["deferred"])
        self.assertEqual(report["recovery_errors"],[{"branch":"failed","error":"Archive HTTP 503: exact content-addressed object"}])
        self.assertIn('grade_matrix={"include":[{"task":{"action":"GRADE","branch":"ready"}}]}',output)
        self.assertEqual(report["source_captures"],0)
        self.assertEqual(events,[]);self.assertEqual(alerts,0)

    def test_finish_persists_partial_catalog_before_publication(self):
        report,events,_,alerts=self.execute("finish",[{"branch":"deferred","status":"RECOVERY_DEFERRED"}])
        self.assertEqual(report["status"],"CATALOG_RECOVERY_PENDING")
        self.assertEqual(report["deferred_recovery_shards"],1)
        self.assertEqual([kind for kind,_ in events],["write","publish"])
        self.assertEqual(events[0][1]["status"],"CATALOG_RECOVERY_PENDING")
        self.assertEqual(events[0][1]["last_run"]["details"]["reason"],"CATALOG_RECOVERY_DEFERRED")
        self.assertEqual(events[0][1],events[1][1]);self.assertEqual(alerts,0)

    def test_failure_and_deferral_remain_visible_together(self):
        report,events,_,alerts=self.execute("finish",[{"branch":"deferred","status":"RECOVERY_DEFERRED"}],failed=True)
        self.assertEqual(report["status"],"PARTIAL_OR_FAILED")
        self.assertEqual(events[0][1]["status"],"HOSTED_PHASES_PARTIAL_OR_FAILED")
        self.assertEqual(events[0][1]["last_run"]["details"]["deferred_recovery_shards"],1)
        self.assertEqual(alerts,1)

    def test_cursor_changes_are_durable_with_real_registry_writer(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);remote=root/"remote.git"
            subprocess.run(["git","init","--bare","--quiet",str(remote)],check=True)
            source=archive.FileArchive(root/"archive")
            writer=runner.RegistryWriter(root/"writer",archive=source,remote_url=remote,allow_local_test_remote=True)
            original=writer.write(writer.prepare());before=writer.commit
            cursor={"schema_version":engine.RECOVERY_CURSOR_SCHEMA,"current_after":None,
                "past_after":"records/sdv-prod-20261202-401910068-"+"a"*12+"-s0"}
            value=deepcopy(original)
            value["last_run"]={"run_id":1,"run_attempt":1,"observed_at":stamp(common.now()),
                "status":"CATALOG_RECOVERY_PENDING","details":{engine.RECOVERY_CURSOR_KEY:cursor}}
            first=writer.write(value)
            self.assertNotEqual(writer.commit,before);first_head=writer.commit
            # A routine tick with exactly the same progress stays idempotent.
            tick=deepcopy(first);tick["last_run"]["run_id"]=2
            self.assertEqual(writer.write(tick),first);self.assertEqual(writer.commit,first_head)
            next_value=deepcopy(first)
            next_value["last_run"]["details"][engine.RECOVERY_CURSOR_KEY]["past_after"]=cursor["past_after"][:-1]+"1"
            second=writer.write(next_value)
            self.assertNotEqual(writer.commit,first_head)
            independent=runner.RegistryWriter(root/"independent",archive=archive.FileArchive(root/"archive"),
                remote_url=remote,allow_local_test_remote=True)
            self.assertEqual(independent.prepare(),second)
            self.assertEqual(second["last_run"]["details"][engine.RECOVERY_CURSOR_KEY]["past_after"],cursor["past_after"][:-1]+"1")
            invalid=deepcopy(second)
            invalid["last_run"]["details"][engine.RECOVERY_CURSOR_KEY]["past_after"]="arbitrary/branch"
            with self.assertRaises(IntegrityError):writer.write(invalid)

    def test_routine_finish_details_keep_advisory_recovery_cursor(self):
        cursor={"schema_version":engine.RECOVERY_CURSOR_SCHEMA,"current_after":None,
            "past_after":"records/sdv-prod-20261202-401910068-"+"b"*12+"-s0"}
        registry=runner.empty_registry()
        registry["last_run"]={"details":{engine.RECOVERY_CURSOR_KEY:cursor}}
        next_details=engine.retain_recovery_cursor(registry,{"reason":"CATALOG_RECOVERY_DEFERRED"})
        self.assertEqual(next_details[engine.RECOVERY_CURSOR_KEY],cursor)
        self.assertEqual(next_details["reason"],"CATALOG_RECOVERY_DEFERRED")
        self.assertEqual(registry["last_run"]["details"],{engine.RECOVERY_CURSOR_KEY:cursor})

    def test_actual_recovery_error_context_survives_finish_and_report(self):
        message="Archive HTTP 503: immutable-object.z; same-route retry exhausted"
        report,events,_,alerts=self.execute("finish",[
            {"branch":"failed","status":"RECOVERY_FAILED","error":message}])
        self.assertEqual(report["status"],"PARTIAL_OR_FAILED")
        self.assertEqual(report["recovery_errors"],[{"branch":"failed","error":message}])
        self.assertEqual(events[0][1]["last_run"]["details"]["recent_errors"],
            [{"phase":"CATALOG_RECOVERY","branch":"failed","error":message}])
        self.assertEqual(alerts,1)


if __name__ == "__main__":
    unittest.main()
