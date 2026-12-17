"""Synthetic native phases with actual local archives and bare-Git recovery.

No provider requests, reviewed activation, real history fit or issued predictions.
Only the hosted-auth boundary and mathematical fitting use explicit test doubles.
"""
from copy import deepcopy
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path
import subprocess
import os
import multiprocessing
import shutil
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from multisport_lab import sdv_production_archive as archives
from multisport_lab import sdv_production_common as common
from multisport_lab import sdv_production_coordinator as engine
from multisport_lab import sdv_production_forecasts as forecasts
from multisport_lab import sdv_production_remote as remote
from multisport_lab import sdv_production_runner as runner
from multisport_lab.integrity import IntegrityError, canonical, digest, stamp, utc
import test_sdv_production_store as store_fixture


class LocalRegistryWriter:
    """An explicit local index double; never a GitHub checkpoint claim."""
    def __init__(self):self.history=[]
    def write(self,body):
        body=common.seal({key:value for key,value in deepcopy(body).items() if key != "registry_id"}|{"updated_at":stamp(common.now())},"registry_id")
        runner.validate_registry(body);self.history.append(deepcopy(body));return deepcopy(body)


class ProductionCoordinatorTests(unittest.TestCase):
    def setUp(self):
        self.case=store_fixture.ProductionStoreTests("test_independent_archive_restart_keeps_exact_originals_and_all14_categories")
        self.addCleanup(self.case.doCleanups);self.case.setUp()
        self.fixture=self.case.fixture;self.folder=self.case.folder;self.archive=self.case.archive
        self.fixture.schedule=self.fixture.schedule[:1]
        self.fixture.roster=[row for row in self.fixture.roster if row["athlete_id"] in {"1000","1020"}]
        self.fixture.now=utc("2026-10-23T13:17:00.000000Z")
        self.writer=LocalRegistryWriter();self.packs={};self.calls=[]
        self.git("init","--quiet","-b","main",cwd=self.case.source)
        self.git("add",".",cwd=self.case.source)
        self.git("-c","user.name=Invented Local Test","-c","user.email=synthetic@example.invalid","commit","--quiet","-m","Synthetic parent history",cwd=self.case.source)
        self.base=self.git("rev-parse","HEAD",cwd=self.case.source).stdout.decode().strip()
        self.bare=self.folder/"remote.git";self.git("init","--bare","--quiet",str(self.bare),cwd=self.folder)
        self.git("push",str(self.bare),"HEAD:refs/heads/main",cwd=self.case.source)
        history=[SimpleNamespace(outcome_available_at=utc("2025-01-02T00:00:00.000000Z"))]*common.HISTORY_ROWS
        self.history_patch=patch.object(forecasts,"retained_history",return_value=(self.case.history_ref,history,{}))
        self.history_patch.start();self.addCleanup(self.history_patch.stop)
        def prepared(history,target,*,mode):
            return SimpleNamespace(started_at=self.fixture.now,for_target=lambda selected:self.case.laws(history,selected))
        self.laws_patch=patch.object(forecasts,"PreparedLaws",side_effect=prepared)
        self.laws_patch.start();self.addCleanup(self.laws_patch.stop)
        self.count=0;self.current=self.coordinator()

    def git(self,*args,cwd):
        result=subprocess.run(["git",*args],cwd=cwd,capture_output=True,timeout=30)
        self.assertEqual(result.returncode,0,result.stderr.decode(errors="replace"));return result

    def remote_factory(self,*args,**kwargs):
        kwargs.update(base_commit=self.base,remote_url=self.bare,allow_local_test_remote=True)
        return remote.ProductionGitCheckpointWriter(*args,**kwargs)

    def coordinator(self,registry=None):
        self.count+=1
        result=engine.Coordinator(registry or runner.empty_registry(),self.writer,self.archive,None,self.folder/("worker-"+str(self.count)),
            mode="DEVELOPMENT_ONLY",source_root=self.case.source,binding=self.fixture.binding,collector=self.collect,remote_factory=self.remote_factory)
        # All asset originals, hashes, source semantics, typed DAG, independent
        # archive bytes and Git transport stay real. This bypasses only the
        # production source-pack's hosted run proof for invented fixtures.
        result._pack=lambda ref:self.recover_pack(ref)
        return result

    def recover_pack(self,ref):
        pack=self.archive.get_json(ref)
        values={row["role"]:self.archive.recover_source(row["source_ref"]) for row in pack["sources"]}
        return pack,values

    def collect(self,root,archive,*,season,tag,opens_at,closes_at,final,authorization):
        self.calls.append((final,deepcopy(self.current.registry["attempts"])))
        # Prove a retained index reservation precedes the would-be collector.
        self.assertTrue(self.writer.history)
        self.assertEqual(self.writer.history[-1]["attempts"][-1]["status"],"RESERVED")
        # Distinct invented attempts have distinct actual fixture clocks. This
        # is not a measurement of provider or hosted-run latency.
        self.fixture.now+=timedelta(seconds=1)
        if final:
            refs=self.case.final_sources(points=getattr(self,"points",12));roles=("schedule","boxscore")
        else:
            values=self.fixture.assets();refs=self.case.retain_assets(values);roles=("schedule","roster")
        body=common.seal({"schema_version":"synthetic-local-source-pack-v1","sources":[
            {"role":role,"source_ref":ref} for role,ref in zip(roles,refs)],"requests":[{"synthetic_not_executed":True,"retrieval_started_at":stamp(common.now()-timedelta(seconds=1)),
                "retrieved_at":stamp(common.now())} for _ in range(4)],"captured_at":stamp(common.now())},"source_pack_id")
        ref=archive.put_json(body,tag=tag);self.packs[digest(ref)]=body;return ref,body

    def planned(self):
        self.assertEqual(self.current.prepare_tasks(),[])
        self.assertEqual(len(self.current.registry["days"][0]["shards"]),1)
        self.assertEqual(len(self.calls),1)

    def prepared(self):
        self.planned();self.fixture.now=self.case.start-timedelta(minutes=140)
        tasks=self.current.prepare_tasks();self.assertEqual([row["action"] for row in tasks],["PREPARE"])
        report=self.current.work(tasks[0]);self.assertEqual(report["status"],"PREPARED",report)
        self.assertNotIn("durability_error",report)
        recovered=self.current.refresh();self.assertEqual(recovered[0]["status"],"INDEPENDENTLY_RECOVERED",recovered)
        self.assertEqual(self.current.prepare_tasks(),[])
        return tasks[0]

    def issued(self):
        task=self.prepared();self.fixture.now=self.case.cutoff+timedelta(seconds=1)
        tasks=self.current.prepare_tasks();self.assertEqual([row["action"] for row in tasks],["ISSUE"])
        report=self.current.work(tasks[0]);self.assertEqual(report["status"],"ISSUED_PENDING_OUTCOMES",report)
        self.assertNotIn("durability_error",report)
        self.assertEqual(report["counts"]["forecasts"],4);self.assertEqual(report["genuine_issued"],0)
        self.current.refresh();self.assertEqual(self.current.prepare_tasks(),[])
        return tasks[0]

    def test_cold_global_reserve_precedes_writes_and_rejects_false_snapshot_capacity(self):
        self.planned();registry=deepcopy(self.current.registry)
        cold=self.coordinator(registry)
        self.assertEqual(cold.archive.reserved_bytes,registry["archive_budget"]["reserved_bytes"])
        self.assertEqual(cold.archive.reserved_objects,registry["archive_budget"]["reserved_objects"])
        # Admission uses the actual one-shard cohort, never a hypothetical
        # maximum league population.
        self.assertEqual(len(registry["archive_budget"]["shards"]),1)
        self.assertLess(cold.archive.reserved_objects,100000)
        with patch.object(cold.archive,"quota",return_value={"fits":False}):
            calls=len(self.calls)
            with self.assertRaisesRegex(IntegrityError,"Archive quota"):
                cold._reserve_archive(source_headroom=64*1024*1024)
            self.assertEqual(len(self.calls),calls)
        # Cold readers cannot trust a merely checksum-consistent summary that
        # contradicts its exact archived snapshot bytes.
        self.fixture.now=self.case.start-timedelta(minutes=140)
        task=self.current.prepare_tasks()[0];self.current.work(task);self.current.refresh()
        registry=deepcopy(self.current.registry);row=registry["archive_budget"]["shards"][0]
        original=self.archive.get_json(row["snapshot_ref"])
        forged=deepcopy(original);forged["ledger_snapshot"]["capacity"]=engine.ProductionStore(self.folder/"empty-store",source_root=self.case.source).capacity()
        with patch.object(self.archive,"get_json",return_value=forged):
            with self.assertRaises(IntegrityError):self.coordinator(registry)

    def test_unchanged_head_probe_skips_only_exact_prior_typed_readback(self):
        self.prepared();shard=self.current.registry["days"][0]["shards"][0]
        self.current.mode="PROSPECTIVE_RESEARCH"
        same=SimpleNamespace(stdout=(shard["latest_commit"]+"\trefs/heads/"+shard["branch"]+"\n").encode())
        with patch.object(self.current,"_authority"),patch.object(self.current,"_save"),patch.object(runner,"_git",return_value=same) as probe,patch.object(self.current,"_read_store",side_effect=IntegrityError("changed path must recover")) as recover:
            result=self.current.refresh()
            self.assertEqual(result[0]["status"],"UNCHANGED_INDEPENDENTLY_RECOVERED_HEAD")
            self.assertEqual(probe.call_count,1);recover.assert_not_called()
            different=SimpleNamespace(stdout=("f"*40+"\trefs/heads/"+shard["branch"]+"\n").encode())
            probe.return_value=different
            result=self.current.refresh()
            self.assertEqual(result[0]["status"],"RECOVERY_FAILED");recover.assert_called_once()

    def test_empty_plan_cannot_disappear_before_its_calendar_archive(self):
        for field in ("date","start_date","game_date_time"):
            self.fixture.schedule[0][field]="2026-10-25T00:00:00.000000Z"
        self.assertEqual(self.current.prepare_tasks(),[])
        day=deepcopy(self.current.registry["days"][0])
        self.assertEqual(day["status"],"NO_ELIGIBLE_EVENTS")
        self.fixture.now=utc("2026-10-30T22:34:00.000000Z")
        self.current._retention()
        self.assertEqual(self.current.registry["days"],[day])
        self.assertEqual(self.current.registry["archived_days"],[])
        self.fixture.now=utc("2026-10-31T03:00:00.000000Z")
        with patch.object(self.archive,"fresh_reader",side_effect=IntegrityError("archive interrupted")):
            with self.assertRaisesRegex(IntegrityError,"archive interrupted"):
                self.current._retention()
        self.assertEqual(self.current.registry["days"],[day])
        self.current._retention()
        self.assertEqual(self.current.registry["days"],[])
        pointer=self.current.registry["archived_days"][0]
        self.assertEqual(self.archive.fresh_reader().get_json(pointer["archive_ref"]),day)

    def test_expired_untouched_day_releases_reserve_only_after_cold_archive_recovery(self):
        self.planned()
        day = deepcopy(self.current.registry["days"][0])
        registry = deepcopy(self.current.registry)
        full_objects = registry["archive_budget"]["reserved_objects"]
        self.fixture.now = self.case.start + timedelta(hours=1)
        self.current._retention()
        self.assertEqual(self.current.registry["days"], [])
        archived = self.current.registry["archived_days"][0]
        self.assertEqual(self.archive.fresh_reader().get(archived["archive_ref"], runner.MAX_INDEX_BYTES), canonical(day))
        cold = self.coordinator(self.writer.history[-1])
        self.assertEqual(cold.archive.reserved_objects, full_objects - 655 - 1876 - 256)
        cold._retention()
        self.assertEqual(cold.registry["archived_days"], [archived])
        missing = self.coordinator(registry)
        with patch.object(self.archive, "fresh_reader", side_effect=IntegrityError("cold readback failed")):
            missing._retention()
        self.assertEqual(missing.registry["days"], [day])
        self.assertEqual(missing.registry["archived_days"], [])
        self.assertEqual(missing.reports[0]["phase"], "EXPIRED_PLAN_ARCHIVE")

    def test_expired_day_reserves_potential_unindexed_originals(self):
        self.planned()
        day = self.current.registry["days"][0]
        plan = self.archive.get_json(day["plan_ref"])
        self.fixture.now = self.case.start + timedelta(hours=1)
        self.current.mode = "PROSPECTIVE_RESEARCH"
        with patch.object(runner, "_git") as git:
            git.return_value.stdout = b"an unacknowledged original head"
            self.assertFalse(self.current._untouched_expired_day(day, plan, self.fixture.now, self.case.start))
            self.assertIn("refs/heads/" + day["shards"][0]["branch"], git.call_args.args)
            git.side_effect = IntegrityError("unable to prove absence")
            with self.assertRaisesRegex(IntegrityError, "unable to prove absence"):
                self.current._untouched_expired_day(day, plan, self.fixture.now, self.case.start)
            git.reset_mock(side_effect=True)
            self.current.registry["attempts"].append({"phase":"INPUT", "scope":[day["shards"][0]["cycle_id"]]})
            self.assertFalse(self.current._untouched_expired_day(day, plan, self.fixture.now, self.case.start))
            git.assert_not_called()

    def test_rejected_plan_reservation_preserves_live_grading_budget(self):
        self.planned()
        budget = self.current.registry["archive_budget"]
        with self.assertRaisesRegex(IntegrityError, "requested shards=150; objects used="):
            self.current._reserve_archive(additional_shards=150)
        self.assertEqual(self.archive.reserved_objects, budget["reserved_objects"])
        self.assertEqual(self.archive.reserved_bytes, budget["reserved_bytes"])
        self.assertTrue(self.archive.quota(self.current.tag)["fits"])

    def test_routine_registry_save_preserves_bounded_advisory_recovery_cursor(self):
        self.planned();branch=self.current.registry["days"][0]["shards"][0]["branch"]
        cursor={"schema_version":engine.RECOVERY_CURSOR_SCHEMA,"current_after":None,"past_after":branch}
        self.current.mode="PROSPECTIVE_RESEARCH";self.current.authorization={"run_id":123,"run_attempt":1}
        with patch.object(self.current,"_authority"):
            self.current._save("CATALOG_SHARD_RECOVERY_FAILED",{engine.RECOVERY_CURSOR_KEY:cursor})
            self.current._save("TASKS_READY",{"tasks":0})
        self.assertEqual(self.current.registry["last_run"]["details"][engine.RECOVERY_CURSOR_KEY],cursor)
        self.assertEqual(self.writer.history[-1]["last_run"]["details"][engine.RECOVERY_CURSOR_KEY],cursor)
        preserved=engine.retain_recovery_cursor(self.current.registry,{"finish":"failed"})
        self.assertEqual(preserved[engine.RECOVERY_CURSOR_KEY],cursor)
        self.assertEqual(preserved["finish"],"failed")
        invalid=deepcopy(cursor);invalid["past_after"]="unbounded-other-repository-branch"
        with self.assertRaises(IntegrityError):engine.retain_recovery_cursor(self.current.registry,{engine.RECOVERY_CURSOR_KEY:invalid})

    def test_parallel_workers_keep_all_other_shards_and_metadata_in_the_reserve(self):
        self.planned();budget=self.current._budget()
        self.current._reserve_archive()
        from multisport_lab.sdv_production_store import archive_liability
        own=budget["shards"][0]["capacity"]
        self.assertEqual(self.archive.reserved_bytes-archive_liability(own),budget["shared_source_bytes"]+budget["parallel_headroom_bytes"]+budget["shared_metadata_bytes"])
        self.assertEqual(self.archive.reserved_objects-runner.archive_object_liability(own),1876+256+4096)
        self.assertEqual(budget["parallel_headroom_bytes"],16*16*1024*1024)

    def test_complete_native_local_phases_recover_exact_forecasts_and_separate_grades(self):
        descriptor=self.issued();registry=deepcopy(self.current.registry)
        original=self.current._store(engine.validate_task(self.archive.get_json(descriptor["task_ref"])))[0].recover()
        self.assertTrue(all(len(body["categories"]) == 14 and body["issued_at"] is None for _,body in original["forecasts"]))
        # A new work tree independently fetches every retained original, with no
        # source collection or generation needed merely to recover.
        self.current=self.coordinator(registry);self.current.refresh()
        self.assertEqual(len(self.calls),2)
        self.fixture.now=self.case.start+timedelta(hours=13,minutes=17)
        tasks=self.current.prepare_tasks();self.assertEqual([row["action"] for row in tasks],["GRADE"])
        report=self.current.work(tasks[0]);self.assertEqual(report["status"],"STATISTICAL_GRADING_RETAINED",report)
        self.assertEqual(report["counts"],{"forecasts":4,"outcomes":2,"grades":4})
        self.assertEqual(report["genuine_issued"],0)
        self.current.refresh();before=len(self.calls)
        # Two bounded final snapshots are possible per day; after the second
        # observation is acknowledged there is no repeated grade task.
        more=self.current.prepare_tasks()
        if more:self.current.work(more[0]);self.current.refresh()
        self.assertEqual(self.current.prepare_tasks(),[])
        self.assertLessEqual(len(self.calls)-before,1)
        task=engine.validate_task(self.archive.get_json(descriptor["task_ref"]))
        recovered=self.current._store(task)[0].recover()
        self.assertEqual(recovered["forecasts"],original["forecasts"])
        self.assertTrue(all(body["financial_settlement"] == "NOT_EVALUATED" for _,body in recovered["grades"]))

    def test_restart_does_not_regenerate_or_rebind_and_derived_acks_are_durable(self):
        descriptor=self.issued();calls=len(self.calls);registry=deepcopy(self.current.registry)
        self.current=self.coordinator(registry)
        with patch.object(forecasts,"generate_pair",side_effect=AssertionError("Must recover originals")):
            report=self.current.work(descriptor)
        self.assertEqual(report["counts"]["forecasts"],4)
        self.assertEqual(len(self.calls),calls)
        self.current.refresh();self.assertEqual(self.current.prepare_tasks(),[])
        shard=self.current.registry["days"][0]["shards"][0]
        self.assertEqual(shard["issued_input_task_ref"],shard["input_task_ref"])
        self.assertIsNotNone(shard["snapshot_ref"])

    def test_late_worker_preserves_originals_without_filling_or_new_source(self):
        descriptor=self.issued();calls=len(self.calls)
        self.fixture.now=self.case.cutoff+timedelta(minutes=16)
        report=self.current.work(descriptor)
        self.assertEqual(report["status"],"FAILED_OR_PARTIAL");self.assertIn("window",report["error"])
        self.assertEqual(report["counts"]["forecasts"],4);self.assertNotIn("durability_error",report)
        self.assertEqual(len(self.calls),calls)

    def test_no_originals_no_final_capture_and_no_forged_owner_capability(self):
        self.prepared();calls=len(self.calls);self.fixture.now=self.case.start+timedelta(hours=13,minutes=17)
        self.assertEqual(self.current.prepare_tasks(),[])
        self.assertFalse(any(final for final,_ in self.calls[calls:]))
        with self.assertRaises(IntegrityError):
            engine.Coordinator(runner.empty_registry(),self.writer,self.archive,{"approved":True},self.folder/"forged")

    def test_capture_quota_and_attempt_failures_precede_more_provider_requests(self):
        self.planned();self.fixture.now=self.case.start-timedelta(minutes=140)
        with patch.object(self.archive,"quota",return_value={"fits":False}):
            self.assertEqual(self.current.prepare_tasks(),[])
        self.assertEqual(len(self.calls),1)
        def failed(*args,**kwargs):
            self.fixture.now+=timedelta(seconds=1)
            raise IntegrityError("Invented source failure")
        self.current.collector=failed
        self.assertEqual(self.current.prepare_tasks(),[])
        self.assertEqual(self.current.registry["attempts"][-1]["status"],"FAILED")
        self.assertIsNotNone(self.current.registry["attempts"][-1]["source_pack_ref"])
        self.current.prepare_tasks()
        attempts=len(self.current.registry["attempts"])
        self.current.prepare_tasks();self.assertEqual(len(self.current.registry["attempts"]),attempts)
        self.assertEqual(sum(row["phase"] == "INPUT" for row in self.current.registry["attempts"]),2)
        self.assertTrue(any("attempt" in row["error"].lower() for row in self.current.reports))

    def test_process_death_after_local_original_blocks_fresh_host_regeneration(self):
        self.prepared();self.fixture.now=self.case.cutoff+timedelta(seconds=1)
        descriptor=self.current.prepare_tasks()[0];registry=deepcopy(self.current.registry)
        original_append=engine.ProductionStore.append_body
        def killed_worker():
            def append(store,body,**kwargs):
                reference=original_append(store,body,**kwargs)
                if body.get("schema_version") == common.FORECAST_SCHEMA and body.get("model_key") == "R0":
                    os._exit(77)  # Deliberately bypasses Python finally/atexit.
                return reference
            with patch.object(engine.ProductionStore,"append_body",new=append):self.current.work(descriptor)
            os._exit(78)
        child=multiprocessing.get_context("fork").Process(target=killed_worker);child.start();child.join(20)
        if child.is_alive():child.kill();child.join();self.fail("Bounded synthetic crash fixture did not finish")
        self.assertEqual(child.exitcode,77)
        originals=list((self.current.root/"shards").glob("*/records/forecasts/*.json"))
        self.assertEqual(len(originals),1);raw=originals[0].read_bytes()
        self.fixture.now+=timedelta(seconds=14);self.current=self.coordinator(registry)
        with patch.object(forecasts,"PreparedLaws") as math:
            report=self.current.work(descriptor)
            self.assertEqual(report["status"],"FAILED_OR_PARTIAL",report)
            self.assertIn("remains OPEN",report["error"]);math.assert_not_called()
        self.assertEqual(report["counts"]["forecasts"],0)
        self.assertEqual(originals[0].read_bytes(),raw)
        task=engine.validate_task(self.archive.get_json(descriptor["task_ref"]))
        recovered=self.current._store(task)[0].recover()
        opened=[body for _,body in recovered["records"] if body.get("status") == runner.ISSUE_OPEN]
        closed=[body for _,body in recovered["records"] if body.get("status") == runner.ISSUE_CLOSED]
        self.assertEqual(len(opened),1);self.assertEqual(closed,[])
        self.assertEqual(len(self.calls),2)
        # Explicitly restore the killed worker's emergency ledger bytes into a
        # third isolated root. Their acknowledgment may progress without math;
        # recovery still cannot close that process's unknown attempt or fill a
        # missing peer automatically.
        original_root=originals[0].parents[1]
        self.current=self.coordinator(registry)
        name=task["branch"].replace("/","-")
        restored=self.current.root/"shards"/name/"records"
        shutil.copytree(original_root,restored,dirs_exist_ok=True)
        with patch.object(forecasts,"PreparedLaws") as math:
            report=self.current.work(descriptor);math.assert_not_called()
        self.assertEqual(report["status"],"FAILED_OR_PARTIAL",report)
        self.assertIn("remains OPEN",report["error"]);self.assertEqual(report["counts"]["forecasts"],1)
        disk=self.current._store(task)[0];ref,body=disk.recover()["forecasts"][0]
        self.assertIsNotNone(disk.admission(ref)["remote_recovered_at"])
        self.assertEqual((Path(disk.root)/"records/forecasts"/(ref.record_id+".json")).read_bytes(),raw)

    def test_complete_recovered_open_attempt_needs_no_generation_or_fabricated_closure(self):
        self.prepared();self.fixture.now=self.case.cutoff+timedelta(seconds=1)
        descriptor=self.current.prepare_tasks()[0];registry=deepcopy(self.current.registry)
        def killed_after_originals():
            with patch.object(engine,"close_issuance_attempt",side_effect=lambda *args,**kwargs:os._exit(79)):
                self.current.work(descriptor)
            os._exit(78)
        child=multiprocessing.get_context("fork").Process(target=killed_after_originals);child.start();child.join(20)
        if child.is_alive():child.kill();child.join();self.fail("Bounded original-completion fixture did not finish")
        self.assertEqual(child.exitcode,79);self.fixture.now+=timedelta(seconds=14)
        self.current=self.coordinator(registry)
        with patch.object(forecasts,"PreparedLaws") as math:
            report=self.current.work(descriptor);math.assert_not_called()
        self.assertEqual(report["status"],"RECOVERED_ORIGINALS_OPEN_ATTEMPT",report)
        self.assertEqual(report["counts"]["forecasts"],4)
        task=engine.validate_task(self.archive.get_json(descriptor["task_ref"]))
        rows=self.current._store(task)[0].records()
        self.assertEqual(sum(body.get("status") == runner.ISSUE_OPEN for _,body in rows),1)
        self.assertFalse(any(body.get("status") == runner.ISSUE_CLOSED for _,body in rows))

    def test_interrupted_peer_is_preserved_and_restart_generates_only_missing_originals(self):
        self.prepared();self.fixture.now=self.case.cutoff+timedelta(seconds=1)
        descriptor=self.current.prepare_tasks()[0]
        original=engine.ProductionStore.append_body;interrupted=[False]
        def append(store,body,**kwargs):
            if body.get("schema_version") == common.FORECAST_SCHEMA and body.get("model_key") == "K0" and not interrupted[0]:
                interrupted[0]=True;raise InterruptedError("Invented interruption before peer write")
            return original(store,body,**kwargs)
        with patch.object(engine.ProductionStore,"append_body",new=append):report=self.current.work(descriptor)
        self.assertEqual(report["status"],"FAILED_OR_PARTIAL");self.assertEqual(report["counts"]["forecasts"],1)
        task=engine.validate_task(self.archive.get_json(descriptor["task_ref"]))
        first_store=self.current._store(task)[0];retained=first_store.recover()["forecasts"][0]
        statuses=[body for _,body in first_store.records() if body["schema_version"] == common.STATUS_SCHEMA]
        self.assertEqual(sum(body["status"] == runner.ISSUE_OPEN for body in statuses),1)
        self.assertEqual(sum(body["status"] == runner.ISSUE_CLOSED for body in statuses),1)
        with self.assertRaisesRegex(IntegrityError,"this process"):
            engine.close_issuance_attempt(first_store,deepcopy(next(body for body in statuses if body["status"] == runner.ISSUE_OPEN)),checkpoint=lambda _:None)
        self.current=self.coordinator(deepcopy(self.current.registry));report=self.current.work(descriptor)
        self.assertEqual(report["counts"]["forecasts"],4);self.assertEqual(report["genuine_issued"],0)
        self.assertIn(retained,self.current._store(task)[0].recover()["forecasts"])
        self.assertEqual(len(self.calls),2)

    def test_keyboard_interrupt_retains_incomplete_grade_status_that_public_recovery_accepts(self):
        self.issued();self.fixture.now=self.case.start+timedelta(hours=13,minutes=17)
        descriptor=self.current.prepare_tasks()[0]
        for interrupted in (KeyboardInterrupt("invented SIGINT"),SystemExit("invented termination")):
            with self.subTest(interruption=type(interrupted).__name__):
                with patch.object(self.current,"_grade",side_effect=interrupted):
                    report=self.current.work(descriptor)
                self.assertEqual(report["status"],"FAILED_OR_PARTIAL",report)
                self.assertEqual(report["counts"],{"forecasts":4,"outcomes":0,"grades":0})
                self.assertIn(type(interrupted).__name__,report["error"])
                task=engine.validate_task(self.archive.get_json(descriptor["task_ref"]))
                records=self.current._store(task)[0].records()
                statuses=[body for _,body in records if body["schema_version"] == common.STATUS_SCHEMA and body["phase"] == "GRADE"]
                self.assertTrue(statuses)
                self.assertTrue(all(body["status"] == "FAILED_OR_PARTIAL" and body["details"]["processing_complete"] is False for body in statuses))
                self.assertTrue(any(type(interrupted).__name__ in body["details"]["error"] for body in statuses))
                from multisport_lab.sdv_production_publication import unresolved_grading,project_original,PUBLIC_SCHEMAS
                public_records=[project_original(ref,body) for ref,body in records if body["schema_version"] in PUBLIC_SCHEMAS]
                self.assertEqual(unresolved_grading(public_records),{})

    def test_corrected_sources_append_two_versions_and_never_replace_originals(self):
        descriptor=self.issued();self.fixture.now=self.case.start+timedelta(hours=13,minutes=17)
        first=self.current.prepare_tasks()[0];report=self.current.work(first)
        self.assertEqual(report["counts"],{"forecasts":4,"outcomes":2,"grades":4});self.current.refresh()
        self.points=13;second=self.current.prepare_tasks()[0]
        original=engine.ProductionStore.append_body
        def interrupted_grade(store,body,**kwargs):
            if body.get("schema_version") == common.GRADE_SCHEMA and body.get("model_key") == "K0" and body.get("correction_revision") == 2:
                raise InterruptedError("Invented interruption before corrected peer grade")
            return original(store,body,**kwargs)
        with patch.object(engine.ProductionStore,"append_body",new=interrupted_grade):report=self.current.work(second)
        self.assertEqual(report["status"],"FAILED_OR_PARTIAL")
        self.assertEqual(report["counts"]["forecasts"],4);self.assertEqual(report["counts"]["outcomes"],3)
        # Receipt hash order may encounter the interrupted K0 peer before R0.
        # Either partial retains fewer than both corrected grades; recovery
        # below must fill the exact missing history in either ordering.
        self.assertIn(report["counts"]["grades"],(4,5));self.current.refresh()
        self.points=14;self.fixture.now+=timedelta(days=1)
        third=self.current.prepare_tasks()[0];report=self.current.work(third)
        self.assertEqual(report["grading"]["correction_quota_exhausted"],["1000"])
        self.assertEqual(report["counts"],{"forecasts":4,"outcomes":3,"grades":6})
        task=engine.validate_task(self.archive.get_json(descriptor["task_ref"]))
        result=self.current._store(task)[0].recover();self.assertEqual(len(result["corrections"]),3)
        self.assertEqual(sorted(body["correction_revision"] for _,body in result["outcomes"]),[1,1,2])

    def test_retained_final_evidence_can_finish_after_capture_deadline_without_new_get(self):
        self.issued();self.fixture.now=self.case.start+timedelta(hours=13,minutes=17)
        descriptor=self.current.prepare_tasks()[0];calls=len(self.calls)
        # A deferred worker starts after seven days. Its already-admitted
        # source observation retains its original time; no late data is read.
        self.fixture.now=self.case.start+timedelta(days=8,hours=5)
        tasks=self.current.prepare_tasks();self.assertEqual(len(self.calls),calls)
        self.assertEqual(tasks,[descriptor]);self.assertEqual(len(self.current.registry["days"]),1)
        report=self.current.work(descriptor);self.assertEqual(report["counts"]["grades"],4,report)
        self.current.refresh();self.assertEqual(self.current.prepare_tasks(),[])
        self.assertEqual(self.current.registry["days"],[])
        self.assertEqual(sum(day["game_date"] == "2026-10-24" for day in self.current.registry["archived_days"]),1)

    def test_only_timely_peer_is_scored_while_shared_outcome_keeps_both_originals(self):
        # Actual typed store/admission graph using an invented hosted wire proof;
        # this is not a real authorization or issuance claim.
        self.fixture.now=self.case.cutoff+timedelta(seconds=5)
        refs,bodies=self.case.persisted_pair(ack=False);self.case.ack(refs[0])
        self.assertTrue(self.case.store.admission(refs[0])["eligible"])
        self.assertFalse(self.case.store.admission(refs[1])["eligible"])
        self.fixture.now=self.case.start+timedelta(hours=4)
        final_refs=self.case.final_sources()
        pack={"sources":[{"role":role,"source_ref":ref} for role,ref in zip(("schedule","boxscore"),final_refs)],"captured_at":stamp(common.now())}
        pack_ref=self.archive.put_json(pack,tag=common.archive_month(common.now()))
        self.current.mode="PROSPECTIVE_RESEARCH"
        result=self.current._grade(self.case.store,{"player_ids":[bodies[0]["player_id"]]},self.case.input_ref,pack_ref)
        self.assertEqual(result["grades"],1);self.assertEqual(result["unscored_originals"],[bodies[0]["player_id"]+":K0"])
        self.assertEqual((result["new_outcomes"],result["new_grades"],result["new_scored_grades"]),(1,1,1))
        with patch.object(self.case.store,"recover",wraps=self.case.store.recover) as read:
            replay=self.current._grade(self.case.store,{"player_ids":[bodies[0]["player_id"]]},self.case.input_ref,pack_ref)
            read.assert_called_once_with()
        with self.assertRaisesRegex(IntegrityError,"Duplicate subject"):
            self.current._grade(self.case.store,{"player_ids":[bodies[0]["player_id"]]*2},self.case.input_ref,pack_ref)
        self.assertEqual((replay["new_outcomes"],replay["new_grades"],replay["new_scored_grades"]),(0,0,0))
        recovered=self.case.store.recover();self.assertEqual(len(recovered["forecasts"]),2)
        self.assertEqual(len(recovered["outcomes"]),1);self.assertEqual(len(recovered["grades"]),1)
        self.assertEqual(recovered["grades"][0][1]["model_key"],"R0")
        outcome_ref=recovered["outcomes"][0][0]
        payload=self.case.store.ledger.read(outcome_ref)
        self.assertEqual(len(payload["references"]),2)

    def test_many_readonly_shard_recoveries_keep_constant_disk_and_preserve_worker_state(self):
        retained=self.current.root/"retained-worker-original";retained.write_bytes(b"Keep unacknowledged worker bytes.")
        baseline=self.current._runtime_guard()["actual_bytes"]
        def materialize(task,*,work_root=None):
            self.assertIsNotNone(work_root)
            (work_root/"invented-recovered-cache").write_bytes(b"x"*2048)
            return object(),object()
        with patch.object(self.current,"_store",side_effect=materialize):
            for _ in range(128):
                with self.current._read_store({}):
                    self.assertEqual(self.current._runtime_guard()["actual_bytes"],baseline+2048)
                self.assertEqual(self.current._runtime_guard()["actual_bytes"],baseline)
        self.assertEqual(list(self.current.root.glob("read-only-*")),[])
        self.assertEqual(retained.read_bytes(),b"Keep unacknowledged worker bytes.")

    def test_runtime_budget_rejects_before_materializing_or_collecting(self):
        maximum=common.make_policy()["runtime_disk_bytes"]
        with patch.object(self.current,"_directory_bytes",return_value=maximum),patch.object(self.current,"store_factory") as factory:
            with self.assertRaisesRegex(IntegrityError,"disk budget"):self.current._store({})
            factory.assert_not_called()
            self.assertEqual(self.current.prepare_tasks(),[])
        self.assertEqual(self.calls,[]);self.assertEqual(self.current.registry["attempts"],[])

    def test_runtime_reserves_retained_and_atomic_staging_observation_at_boundary(self):
        maximum=common.make_policy()["runtime_disk_bytes"];caller_reserve=17
        observation_reserve=runner.HOSTED_RUN_OBSERVATION_DISK_RESERVE
        self.assertEqual(observation_reserve,2*640*1024)
        retained=self.current.root/"retained-worker-original";original=b"Preserve original worker bytes."
        retained.write_bytes(original)
        for extra in (-1,0,1):
            actual=maximum-observation_reserve-caller_reserve+extra
            def measured(path):return actual if path == self.current.root else 0
            with self.subTest(extra=extra),patch.object(self.current,"_directory_bytes",side_effect=measured):
                if extra > 0:
                    with self.assertRaisesRegex(IntegrityError,"disk budget"):
                        self.current._runtime_guard(reserve=caller_reserve)
                else:
                    state=self.current._runtime_guard(reserve=caller_reserve)
                    self.assertEqual(state["actual_bytes"],actual)
                    self.assertEqual(state["hosted_run_observation_reserved_bytes"],observation_reserve)
        self.assertEqual(retained.read_bytes(),original)

    def test_captured_input_pack_is_recovered_after_registration_interruption_without_get(self):
        self.planned();self.fixture.now=self.case.start-timedelta(minutes=140)
        day=self.current.registry["days"][0];plan=self.archive.get_json(day["plan_ref"]);event=plan["events"][0]
        original,_=self.current._capture("INPUT",[event["cycle_id"]],season=2027,
            opens=common.clock(event["capture_opens_at"]),closes=common.clock(event["cutoff_at"]))
        self.assertIsNone(self.current.registry["days"][0]["shards"][0]["input_task_ref"])
        # Another event's failure can leave a day-wide marker. It does not
        # invalidate this event's exact already reserved and captured input.
        self.current.registry["days"][0]["status"]="INPUT_UNAVAILABLE"
        self.current._save("SHARED_INPUTS_RETAINED",{"failures":1})
        calls=len(self.calls);registry=deepcopy(self.current.registry)
        self.fixture.now=self.case.start-timedelta(minutes=100)
        self.current=self.coordinator(registry);tasks=self.current.prepare_tasks()
        self.assertEqual([task["action"] for task in tasks],["PREPARE"]);self.assertEqual(len(self.calls),calls)
        task=self.archive.get_json(tasks[0]["task_ref"])
        self.assertEqual(task["input_source_pack_ref"],original)
        self.assertEqual(self.archive.get_json(task["input_ref"])["normalized_at"],stamp(self.fixture.now))

    def test_durable_reservation_finishing_after_t105_cannot_start_new_input_source(self):
        self.planned()
        self.fixture.now=self.case.cutoff-timedelta(minutes=15,seconds=1)
        original_write=self.writer.write
        calls=len(self.calls)
        def delayed_reservation(body):
            retained=original_write(body)
            if retained["attempts"][-1]["status"] == "RESERVED":
                self.fixture.now+=timedelta(seconds=2)
            return retained
        with patch.object(self.writer,"write",side_effect=delayed_reservation):
            with self.assertRaisesRegex(IntegrityError,"T105 during reservation readback"):
                self.current._new_inputs()
        self.assertEqual(len(self.calls),calls)
        attempt=self.current.registry["attempts"][-1]
        self.assertEqual(attempt["phase"],"INPUT")
        self.assertEqual(attempt["status"],"FAILED")
        self.assertEqual(attempt["reserved_gets"],6)
        self.assertIsNone(attempt["used_gets"])
        self.assertIsNotNone(attempt["source_pack_ref"])
        self.assertEqual(self.archive.get_json(attempt["source_pack_ref"])["requests"],[])
        self.assertIsNone(self.current.registry["days"][0]["shards"][0]["input_task_ref"])

    def test_closed_windows_report_unobserved_state_without_replacement_capture(self):
        self.fixture.now=utc("2026-10-23T14:01:00.000000Z")
        self.assertEqual(self.current.prepare_tasks(),[]);self.assertEqual(self.calls,[])
        status=self.current._window_status()
        self.assertEqual(status["reason"],"INCOMPLETE_OR_UNOBSERVED_WINDOW")
        self.assertEqual(status["affected_game_dates"],["2026-10-24"])
        self.fixture.now=utc("2026-10-23T13:17:00.000000Z");self.current=self.coordinator();self.planned()
        self.fixture.now=self.case.cutoff+timedelta(minutes=16)
        self.assertEqual(self.current.prepare_tasks(),[]);self.assertEqual(len(self.calls),1)
        status=self.current._window_status();self.assertEqual(status["unacknowledged_issuance_shards"],1)
        self.assertEqual(len(status["affected_branches"]),1)
        self.assertIsNone(self.current.registry["days"][0]["shards"][0]["input_task_ref"])
        with patch.object(self.current,"_save",wraps=self.current._save) as saved:self.current.refresh()
        self.assertEqual(saved.call_args.args[1]["reason"],"INCOMPLETE_OR_UNOBSERVED_WINDOW")

    def test_two_shard_task_archive_interruption_retries_exact_original_input_atomically(self):
        originals=deepcopy(self.fixture.roster);self.fixture.roster=[]
        for original in originals:
            for index in range(10):
                row=deepcopy(original);pid=str(int(original["athlete_id"])+index)
                row.update(athlete_id=pid,uid="s:40~l:46~a:"+pid,display_name="Invented Player "+pid)
                self.fixture.roster.append(row)
        self.current.prepare_tasks();self.assertEqual(len(self.current.registry["days"][0]["shards"]),2)
        self.fixture.now=self.case.start-timedelta(minutes=140)
        original_put=self.archive.put_json;attempts=[];inputs_seen=[]
        def interrupted(body,**kwargs):
            if body.get("schema_version") == engine.TASK_SCHEMA:
                attempts.append(body["task_id"]);inputs_seen.append(body["input_ref"])
                if len(attempts) == 2:raise IntegrityError("Invented second task archive interruption")
            return original_put(body,**kwargs)
        with patch.object(self.archive,"put_json",side_effect=interrupted):self.assertEqual(self.current.prepare_tasks(),[])
        day=self.current.registry["days"][0]
        self.assertTrue(all(shard["input_task_ref"] is None for shard in day["shards"]))
        self.assertEqual(len(day["pending_inputs"]),1)
        pending=deepcopy(day["pending_inputs"][0]);original_body=self.archive.get_json(pending["input_ref"])
        self.assertEqual(inputs_seen,[pending["input_ref"],pending["input_ref"]])
        calls=len(self.calls);self.fixture.now+=timedelta(minutes=1)
        self.current=self.coordinator(deepcopy(self.current.registry));tasks=self.current.prepare_tasks()
        self.assertEqual([row["action"] for row in tasks],["PREPARE","PREPARE"])
        self.assertEqual(len(self.calls),calls);self.assertEqual(self.current.registry["days"][0]["pending_inputs"],[])
        for descriptor in tasks:
            task=self.archive.get_json(descriptor["task_ref"])
            self.assertEqual(task["input_ref"],pending["input_ref"])
            self.assertEqual(task["input_source_pack_ref"],pending["input_source_pack_ref"])
            self.assertEqual(self.archive.get_json(task["input_ref"]),original_body)

    def test_changed_task_reference_rejected_before_records_are_opened(self):
        self.prepared();self.fixture.now=self.case.cutoff+timedelta(seconds=1)
        task=self.current.prepare_tasks()[0];task["branch"]+="-changed"
        with self.assertRaisesRegex(IntegrityError,"immutable task"):self.current.work(task)


    def test_completed_plan_capture_recovers_after_full_attempt_budget_without_get(self):
        self.current=self.coordinator()
        with patch.object(engine.inputs,"make_plan",side_effect=IntegrityError("Invented normalization interruption")):
            self.assertEqual(self.current.prepare_tasks(),[])
        original=deepcopy(self.current.registry["attempts"][0])
        self.assertEqual(original["status"],"CAPTURED");self.assertEqual(self.current.registry["days"],[])
        pack,sources=self.current._pack(original["source_pack_ref"])
        opens,closes=engine.inputs._planning_window("2026-10-24")
        self.current._capture("PLAN",["2026-10-24"],season=2027,opens=opens,closes=closes)
        attempts=deepcopy(self.current.registry["attempts"])
        self.assertEqual(len(attempts),2);self.assertEqual(len(self.calls),2)
        self.fixture.now+=timedelta(seconds=5)
        self.current=self.coordinator(deepcopy(self.current.registry))
        with patch.object(self.current,"_pack",side_effect=IntegrityError("Invented earliest-pack readback interruption")) as readback:
            self.assertEqual(self.current.prepare_tasks(),[])
        readback.assert_called_once_with(original["source_pack_ref"])
        self.assertEqual(self.current.registry["days"],[]);self.assertEqual(len(self.calls),2)
        self.current=self.coordinator(deepcopy(self.current.registry))
        self.assertEqual(self.current.prepare_tasks(),[])
        day=self.current.registry["days"][0];plan=self.archive.get_json(day["plan_ref"])
        self.assertEqual(day["source_pack_ref"],original["source_pack_ref"])
        self.assertEqual(self.current.registry["attempts"],attempts)
        self.assertEqual(plan["sources"],[sources[role][1] for role in ("schedule","roster")])
        self.assertEqual(len(self.calls),2)
        self.assertEqual(self.current.prepare_tasks(),[]);self.assertEqual(len(self.calls),2)

    def test_target_tbd_failure_keeps_successful_capture_without_plan_or_forecasts(self):
        row=self.fixture.schedule[0]
        row.update(home_id="-1",away_id="-2",home_display_name="TBD",away_display_name="TBD")
        self.current=self.coordinator();self.assertEqual(self.current.prepare_tasks(),[])
        self.assertEqual(self.current.registry["days"],[]);self.assertEqual(len(self.calls),1)
        original=deepcopy(self.current.registry["attempts"][0])
        self.assertEqual(original["status"],"CAPTURED")
        self.assertIsNotNone(original["source_pack_ref"])
        self.assertTrue(any("team ID" in error["error"] for error in self.current.reports))
        self.current=self.coordinator(deepcopy(self.current.registry))
        self.assertEqual(self.current.prepare_tasks(),[]);self.assertEqual(len(self.calls),1)
        self.assertEqual(self.current.registry["attempts"],[original])
        self.assertEqual(self.current.registry["days"],[])
        self.assertFalse(any(self.current.root.rglob("records/forecasts/*.json")))

    def test_plan_recovery_revalidates_staleness_readback_and_closed_window(self):
        assets=self.fixture.assets
        with patch.object(self.fixture,"assets",side_effect=lambda:assets(age=timedelta(hours=36)-timedelta(seconds=30))):
            self.current=self.coordinator()
            with patch.object(engine.inputs,"make_plan",side_effect=IntegrityError("Invented post-capture interruption")):
                self.assertEqual(self.current.prepare_tasks(),[])
        original=deepcopy(self.current.registry["attempts"][0])
        self.fixture.now+=timedelta(minutes=1)
        self.current=self.coordinator(deepcopy(self.current.registry))
        self.assertEqual(self.current.prepare_tasks(),[])
        self.assertTrue(any("stale" in error["error"] for error in self.current.reports))
        with patch.object(self.current,"_pack",side_effect=IntegrityError("Invented independent readback failure")):
            self.assertEqual(self.current.prepare_tasks(),[])
        self.assertTrue(any("readback" in error["error"] for error in self.current.reports))
        self.fixture.now=utc("2026-10-23T14:00:01.000000Z")
        self.assertEqual(self.current.prepare_tasks(),[])
        self.assertEqual(self.current.registry["days"],[]);self.assertEqual(len(self.calls),1)
        self.assertEqual(self.current.registry["attempts"],[original])


    def test_retained_plan_capture_roles_accounting_and_reservation_must_agree(self):
        self.current=self.coordinator()
        with patch.object(engine.inputs,"make_plan",side_effect=IntegrityError("Invented post-capture interruption")):
            self.assertEqual(self.current.prepare_tasks(),[])
        registry=deepcopy(self.current.registry);original=registry["attempts"][0]
        pack,sources=self.current._pack(original["source_pack_ref"])
        short=deepcopy(pack);short["requests"].pop()
        early=deepcopy(pack);early["requests"][0]["retrieval_started_at"]=stamp(common.clock(original["started_at"])-timedelta(seconds=1))
        cases=[("roles",pack,{"schedule":sources["schedule"],"boxscore":sources["roster"]}),
            ("accounting",short,sources),("reservation",early,sources)]
        for name,bad_pack,bad_sources in cases:
            self.current=self.coordinator(deepcopy(registry))
            with self.subTest(case=name),patch.object(self.current,"_pack",return_value=(bad_pack,bad_sources)):
                self.assertEqual(self.current.prepare_tasks(),[])
            self.assertEqual(self.current.registry["days"],[]);self.assertEqual(len(self.calls),1)
            self.assertTrue(any("Retained plan capture" in error["error"] for error in self.current.reports))


class CatalogRecoveryControlTests(unittest.TestCase):
    """Control-flow doubles only; native byte/typed recovery is tested above."""
    def setUp(self):
        self.now=utc("2026-12-10T16:00:00.000000Z")
        clock=patch.object(common,"now",return_value=self.now);clock.start();self.addCleanup(clock.stop)
        self.current=engine.Coordinator.__new__(engine.Coordinator)
        self.current.mode="DEVELOPMENT_ONLY";self.current.source_root=Path("/invented-unread-source")
        self.current._capacity_cache={};self.saved=[];self.opened=[];self.tasks={}
        self.current._authority=lambda:None
        self.current._reserve_archive=lambda:None
        self.current._window_status=lambda:{}
        self.current._save=self.save
        days=[]
        for index in range(6):
            date="2026-12-11" if index == 5 else "2026-12-02"
            event=str(900+index);cycle=common.cycle_id(date,event,"b"*64)
            ref={"tag":"nml-nba-records-v1-202612","name":"object-"+digest(index)+".z",
                "sha256":digest(index),"bytes":10}
            task=common.seal({"schema_version":engine.TASK_SCHEMA,"protocol_id":common.PROTOCOL_ID,
                "mode":"DEVELOPMENT_ONLY","plan_ref":ref,"plan_source_pack_ref":ref,
                "input_ref":ref,"input_source_pack_ref":ref,"branch":common.shard_branch(cycle,0),
                "cycle_id":cycle,"event_id":event,"shard_index":0,"player_ids":["1000"],
                "created_at":stamp(self.now)},"task_id")
            engine.validate_task(task);self.tasks[digest(ref)]=task
            shard={"branch":task["branch"],"input_task_ref":ref,"latest_commit":None,"snapshot_ref":None,
                "prepared_input_task_ref":None,"issued_input_task_ref":None,"final_source_pack_ref":None,
                "graded_source_pack_ref":None}
            day=next((row for row in days if row["game_date"] == date),None)
            if day is None:day={"game_date":date,"plan_id":"b"*64,"shards":[]};days.append(day)
            day["shards"].append(shard)
        self.current.registry={"days":days}
        self.current.archive=SimpleNamespace(get_json=lambda ref:deepcopy(self.tasks[digest(ref)]))
        self.current._read_store=self.read_store

    def save(self,status,details):
        details=engine.retain_recovery_cursor(self.current.registry,details)
        self.current.registry["last_run"]={"details":deepcopy(details)}
        self.saved.append((status,deepcopy(self.current.registry),deepcopy(details)))

    @contextmanager
    def read_store(self,task):
        self.opened.append(task["branch"])
        from multisport_lab.sdv_production_store import empty_capacity
        ref=task["input_ref"]
        recovered={"records":[],"forecasts":[],"capacity":empty_capacity(),"genuine_issued":0,"admissions":{}}
        store=SimpleNamespace(recover=lambda:deepcopy(recovered))
        remote=SimpleNamespace(inspect=lambda:{"commit":digest(task["branch"])[:40],"snapshot_ref":ref})
        yield store,remote

    def heads(self):
        rows=[]
        for day in self.current.registry["days"]:
            for shard in day["shards"]:
                rows.append((shard["latest_commit"] or "f"*40)+"\trefs/heads/"+shard["branch"]+"\n")
        return SimpleNamespace(stdout="".join(rows).encode())

    def test_bounded_changed_heads_defer_without_dropping_then_resume_exact_heads(self):
        before=deepcopy(self.current.registry)
        first=self.current.refresh()
        self.assertEqual(sum(row["status"] == "INDEPENDENTLY_RECOVERED" for row in first),4)
        self.assertEqual(sum(row["status"] == "RECOVERY_DEFERRED" for row in first),2)
        self.assertEqual(self.opened[0],before["days"][1]["shards"][0]["branch"])
        self.assertEqual([row[0] for row in self.saved], ["CATALOG_SHARD_RECOVERED"]*4+["CATALOG_RECOVERED"])
        self.assertEqual(sum(len(day["shards"]) for day in self.current.registry["days"]),6)
        originals=deepcopy(self.current.registry);first_opened=set(self.opened);self.opened.clear()
        self.current.mode="PROSPECTIVE_RESEARCH"
        with patch.object(runner,"_git",return_value=self.heads()):second=self.current.refresh()
        self.assertEqual(sum(row["status"] == "UNCHANGED_INDEPENDENTLY_RECOVERED_HEAD" for row in second),4)
        self.assertEqual(sum(row["status"] == "INDEPENDENTLY_RECOVERED" for row in second),2)
        self.assertFalse(first_opened.intersection(self.opened))
        for old_day,new_day in zip(originals["days"],self.current.registry["days"]):
            for old,new in zip(old_day["shards"],new_day["shards"]):
                if old["latest_commit"] is not None:self.assertEqual(old,new)

    def test_copying_registry_writer_retains_all_successes_and_restart_skips_them(self):
        original_save=self.save
        def copying_save(status,details):
            original_save(status,details)
            # The real writer independently decodes its committed registry and
            # returns a new object, invalidating every previous mutable alias.
            self.current.registry=deepcopy(self.current.registry)
        self.current._save=copying_save
        first=self.current.refresh()
        self.assertEqual(sum(row["status"] == "INDEPENDENTLY_RECOVERED" for row in first),4)
        completed=lambda registry:sum(shard["latest_commit"] is not None
            for day in registry["days"] for shard in day["shards"])
        self.assertEqual(completed(self.current.registry),4)
        self.assertEqual([completed(row[1]) for row in self.saved],[1,2,3,4,4])
        retained=deepcopy(self.current.registry);previous=set(self.opened);self.opened.clear()
        self.current.registry=deepcopy(retained);self.current.mode="PROSPECTIVE_RESEARCH"
        with patch.object(runner,"_git",return_value=self.heads()):second=self.current.refresh()
        self.assertEqual(sum(row["status"] == "UNCHANGED_INDEPENDENTLY_RECOVERED_HEAD" for row in second),4)
        self.assertEqual(sum(row["status"] == "INDEPENDENTLY_RECOVERED" for row in second),2)
        self.assertEqual(completed(self.current.registry),6)
        self.assertFalse(previous.intersection(self.opened))

    def test_absent_ref_does_not_consume_typed_recovery_slot_and_can_return(self):
        self.current.mode="PROSPECTIVE_RESEARCH"
        missing=self.current.registry["days"][1]["shards"][0]["branch"]
        present=self.heads().stdout
        absent=b"\n".join(line for line in present.splitlines() if missing.encode() not in line)+b"\n"
        with patch.object(runner,"_git",return_value=SimpleNamespace(stdout=absent)):
            first=self.current.refresh()
        self.assertNotIn(missing,self.opened)
        self.assertEqual(self.current.refresh_metrics["changed_shards_attempted"],4)
        self.assertEqual(self.current.refresh_metrics["missing_remote_heads"],1)
        self.assertEqual(next(row for row in first if row["branch"]==missing)["status"],"RECOVERY_FAILED")
        self.assertIsNone(self.current.registry["days"][1]["shards"][0]["latest_commit"])
        with patch.object(runner,"_git",return_value=self.heads()):
            second=self.current.refresh()
        self.assertEqual(next(row for row in second if row["branch"]==missing)["status"],"INDEPENDENTLY_RECOVERED")

    def test_permanent_old_failures_rotate_persistently_past_later_good_heads(self):
        self.now=utc("2026-12-20T16:00:00.000000Z")
        clock=patch.object(common,"now",return_value=self.now);clock.start();self.addCleanup(clock.stop)
        original_read=self.current._read_store
        keys=sorted(shard["branch"] for day in self.current.registry["days"] for shard in day["shards"])
        broken=set(keys[:4]);good=set(keys[4:])
        @contextmanager
        def read_with_permanent_failures(task):
            if task["branch"] in broken:
                self.opened.append(task["branch"])
                raise IntegrityError("Invented permanently unavailable original")
            with original_read(task) as result:yield result
        original_save=self.save
        def copying_save(status,details):
            original_save(status,details);self.current.registry=deepcopy(self.current.registry)
        self.current._read_store=read_with_permanent_failures;self.current._save=copying_save
        first=self.current.refresh()
        self.assertEqual(sum(row["status"] == "RECOVERY_FAILED" for row in first),4)
        self.assertEqual(len(self.opened),4)
        cursor=deepcopy(self.current.registry["last_run"]["details"][engine.RECOVERY_CURSOR_KEY])
        # Ordinary phase metadata must not erase the advisory restart position.
        self.current._save("TASKS_READY",{"tasks":0})
        self.assertEqual(self.current.registry["last_run"]["details"][engine.RECOVERY_CURSOR_KEY],cursor)
        self.current.registry=deepcopy(self.current.registry);self.opened.clear()
        second=self.current.refresh()
        self.assertEqual(sum(row["status"] == "INDEPENDENTLY_RECOVERED" for row in second),2)
        self.assertEqual(set(self.opened[:2]),good)
        self.assertEqual(len(self.opened),4)
        self.current.mode="PROSPECTIVE_RESEARCH";self.opened.clear()
        with patch.object(runner,"_git",return_value=self.heads()):third=self.current.refresh()
        self.assertEqual(sum(row["status"] == "UNCHANGED_INDEPENDENTLY_RECOVERED_HEAD" for row in third),2)
        self.assertFalse(good.intersection(self.opened))
        self.assertEqual(len(self.opened),4)

    def test_current_queue_priority_keeps_one_historical_slot_when_both_are_busy(self):
        future_day=self.current.registry["days"][1];template=deepcopy(future_day["shards"][0])
        original_task=self.tasks[digest(template["input_task_ref"])]
        for index in range(3):
            task=deepcopy(original_task);event=str(2000+index);cycle=common.cycle_id("2026-12-11",event,"b"*64)
            ref={"tag":"nml-nba-records-v1-202612","name":"object-"+digest(event)+".z","sha256":digest(event),"bytes":10}
            task.update(event_id=event,cycle_id=cycle,branch=common.shard_branch(cycle,0),
                plan_ref=ref,plan_source_pack_ref=ref,input_ref=ref,input_source_pack_ref=ref)
            task=common.seal({k:v for k,v in task.items() if k != "task_id"},"task_id")
            engine.validate_task(task);self.tasks[digest(ref)]=task
            shard=deepcopy(template);shard.update(branch=task["branch"],input_task_ref=ref);future_day["shards"].append(shard)
        future={row["branch"] for row in future_day["shards"]};original=self.current._read_store
        @contextmanager
        def fail_current(task):
            if task["branch"] in future:
                self.opened.append(task["branch"]);raise IntegrityError("Invented current bookkeeping failure")
            with original(task) as result:yield result
        self.current._read_store=fail_current
        self.current.refresh()
        self.assertEqual(len(self.opened),4)
        self.assertTrue(all(branch in future for branch in self.opened[:3]))
        self.assertNotIn(self.opened[3],future)
        cursor=self.current.registry["last_run"]["details"][engine.RECOVERY_CURSOR_KEY]
        self.assertEqual(cursor["current_after"],self.opened[2]);self.assertEqual(cursor["past_after"],self.opened[3])

    def test_interruption_preserves_each_completed_catalog_checkpoint(self):
        original=self.current._read_store
        @contextmanager
        def interrupt_third(task):
            if len(self.opened) == 2:raise KeyboardInterrupt("Invented interruption after two durable catalog checkpoints")
            with original(task) as result:yield result
        self.current._read_store=interrupt_third
        with self.assertRaises(KeyboardInterrupt):self.current.refresh()
        self.assertEqual(len(self.opened),2)
        self.assertEqual([row[0] for row in self.saved],["CATALOG_SHARD_RECOVERED"]*2)
        self.assertEqual(sum(shard["latest_commit"] is not None for day in self.saved[-1][1]["days"]
            for shard in day["shards"]),2)
        self.current._read_store=original;prior=set(self.opened);self.opened.clear()
        self.current.mode="PROSPECTIVE_RESEARCH"
        with patch.object(runner,"_git",return_value=self.heads()):restarted=self.current.refresh()
        self.assertEqual(sum(row["status"] == "UNCHANGED_INDEPENDENTLY_RECOVERED_HEAD" for row in restarted),2)
        self.assertFalse(prior.intersection(self.opened))

    def test_post_readback_runtime_failure_cannot_acknowledge_catalog_success(self):
        original=self.current._read_store
        @contextmanager
        def fail_on_exit(task):
            with original(task) as result:yield result
            raise IntegrityError("Invented final aggregate runtime disk guard failure")
        self.current._read_store=fail_on_exit
        rows=self.current.refresh()
        self.assertEqual(sum(row["status"] == "RECOVERY_FAILED" for row in rows),4)
        self.assertEqual(sum(row["status"] == "RECOVERY_DEFERRED" for row in rows),2)
        self.assertEqual(self.current.refresh_metrics["recovered_shards"],0)
        self.assertEqual([row[0] for row in self.saved],["CATALOG_SHARD_RECOVERY_FAILED"]*4+["CATALOG_RECOVERED"])
        self.assertTrue(all(shard["latest_commit"] is None for day in self.current.registry["days"] for shard in day["shards"]))

    def test_failed_attempt_checkpoint_retains_bounded_scrubbed_original_error_context(self):
        @contextmanager
        def broken_original(task):
            raise IntegrityError("HTTP 503 object-abcd.z https://signed.invalid/path?jwt=SECRET token=SECRET ghp_SECRET")
            yield  # Explicit context-manager generator; no readback occurs.
        self.current._read_store=broken_original
        self.current.refresh()
        self.assertEqual(len(self.saved),5)
        for position,(_,_,details) in enumerate(self.saved):
            errors=details["recent_errors"]
            self.assertEqual(len(errors),min(position+1,4))
            for error in errors:
                self.assertEqual(error["phase"],"CATALOG_RECOVERY")
                self.assertIn("HTTP 503",error["error"])
                self.assertIn("object-abcd.z",error["error"])
                self.assertNotIn("SECRET",error["error"])
                self.assertNotIn("?",error["error"])
                self.assertLessEqual(len(error["error"]),240)

    def test_unacknowledged_catalog_checkpoint_stops_before_another_changed_head(self):
        def failed_save(status,details):raise IntegrityError("Invented catalog write unacknowledged")
        self.current._save=failed_save
        with self.assertRaisesRegex(IntegrityError,"unacknowledged"):self.current.refresh()
        self.assertEqual(len(self.opened),1)


if __name__ == "__main__":unittest.main()
