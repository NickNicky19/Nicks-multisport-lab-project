"""Dated aggregate publication from invented original laws and local receipts.

No collected inputs, real forecasts, provider requests, model evaluation or
remote recovery occurs here. Native wire fields are synthetic validator inputs.
"""
from copy import deepcopy
from datetime import timedelta
import hashlib
from types import SimpleNamespace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from multisport_lab import sdv_recovery_summary as summary
from multisport_lab import sdv_production_publication as public
from multisport_lab import sdv_production_forecasts as forecasts
from multisport_lab import sdv_production_runner as runner
from multisport_lab.integrity import IntegrityError, canonical, digest, stamp
from multisport_lab.ledger import LedgerRef
import test_sdv_production_store as fixture


class RecoveredPerformanceTests(unittest.TestCase):
    def setUp(self):
        self.case = fixture.ProductionStoreTests("test_independent_archive_restart_keeps_exact_originals_and_all14_categories")
        self.case.setUp(); self.addCleanup(self.case.doCleanups)
        references, bodies = self.case.persisted_pair()
        self.case.fixture.now = self.case.start+timedelta(hours=4)
        outcome_ref, outcome = self.case.append_outcome(references)
        for reference, body in zip(references, bodies):
            grade = forecasts.make_grade(body, outcome)
            self.case.store.append_body(grade, references=(reference, outcome_ref))
        recovered = self.case.store.recover()
        self.records = [public.project_original(reference, body,
            recovered["admissions"][reference.record_id] if body["schema_version"] == summary.common.FORECAST_SCHEMA else None)
            for reference, body in recovered["records"] if body["schema_version"] in public.PUBLIC_SCHEMAS]
        self.now = self.case.fixture.now
        branch = summary.common.shard_branch(self.case.input["cycle_id"], 0)
        self.source = {"branch": branch, "commit": "a"*40,
            "snapshot_ref": {"tag": "nml-nba-records-v1-202610", "name": "object-"+"b"*64+".z", "sha256": "b"*64, "bytes": 12},
            "snapshot_sha256": self.case.store.snapshot_manifest()["snapshot_id"],
            "projection_sha256": hashlib.sha256(canonical(self.records)).hexdigest(), "recovered_at": stamp(self.now)}
        self.registry = runner.empty_registry(self.now)

    def make(self, records=None, expected=None):
        rows = self.records if records is None else records
        source = {**self.source, "projection_sha256": hashlib.sha256(canonical(rows)).hexdigest()}
        return summary.make_summary([{"source": source, "records": rows}], registry_commit="c"*40,
            registry=self.registry, expected_shards=expected or [source["branch"]], as_of=self.now, generated_at=self.now)

    def reseal(self, body):
        return summary.common.seal({key: value for key, value in body.items() if key != "summary_id"}, "summary_id")

    def served_summary(self, *, body=None, descriptor=None):
        body = self.make() if body is None else body
        descriptor = summary.descriptor(body) if descriptor is None else descriptor
        index, pages = public.make_publication([], now=self.now, registry=self.registry,
            recovered_performance=descriptor)
        index_raw = canonical(index)
        index_sha = hashlib.sha256(index_raw).hexdigest()
        index_path = "sdv-production."+index_sha+".json"
        page_descriptor = {"path":index_path,"sha256":index_sha,"generated_at":index["generated_at"],
            "status":public.STATUS,"retained":False,"error":None}
        self.assertEqual(pages, [])
        return {index_path:index_raw,descriptor["path"]:canonical(body),
            "manifest.json":canonical({"build_commit":"a"*40,"production_research":page_descriptor})}, descriptor

    def test_served_v2_summary_is_typed_and_included_in_durable_proof(self):
        served, descriptor = self.served_summary()
        registry = {**self.registry, "publication":{"state":"DISPATCH_REQUESTED",
            "registry_id":self.registry["registry_id"],"requested_at":stamp(self.now),"dispatch_attempts":1}}
        writer = SimpleNamespace(write=lambda value:value)
        saved = {}
        def put(proof, *, tag):
            saved["proof"] = deepcopy(proof)
            return {"tag":tag}
        archive = SimpleNamespace(put_json=put,fresh_reader=lambda:SimpleNamespace(get_json=lambda _:saved["proof"]))
        with patch.object(runner,"_public_get",side_effect=lambda path,limit:served[path]):
            result = runner.reconcile_publication(registry,writer,archive)
        self.assertEqual(result["publication"]["state"], "PUBLICATION_VERIFIED")
        self.assertIn({k:descriptor[k] for k in ("path","bytes","sha256")}, saved["proof"]["assets"])
        registry["publication"].update(state="DISPATCH_REQUESTED")
        archive.fresh_reader=lambda:SimpleNamespace(get_json=lambda _:{})
        with patch.object(runner,"_public_get",side_effect=lambda path,limit:served[path]):
            result = runner.reconcile_publication(registry,writer,archive)
        self.assertEqual(result["publication"]["state"], "DISPATCH_REQUESTED")
        self.assertIn("not independently recovered",result["publication"]["error"])

    def test_served_v2_summary_missing_corrupted_oversized_and_budget(self):
        served, descriptor = self.served_summary()
        path = descriptor["path"]
        original = served[path]
        registry_id = self.registry["registry_id"]
        for perturbation, expected in ((None,"Missing recovered performance"),
                                       (b"x"+original[1:],"recovered performance hash differs"),
                                       (original[:-1],"recovered performance size differs"),
                                       (original+b"x","recovered performance exceeds")):
            def request(asset, limit):
                if asset != path:return served[asset]
                if perturbation is None:raise FileNotFoundError("Missing recovered performance")
                self.assertEqual(limit, descriptor["bytes"])
                return perturbation
            with self.subTest(expected=expected),patch.object(runner,"_public_get",side_effect=request):
                with self.assertRaisesRegex((IntegrityError, FileNotFoundError), expected):
                    runner.verify_publication(registry_id)
        index_raw = next(raw for name, raw in served.items() if name.startswith("sdv-production."))
        with patch.object(public,"MAX_TOTAL_BYTES",len(index_raw)+len(original)-1), \
                patch.object(runner,"_public_get",side_effect=lambda asset,limit:served[asset]) as request:
            with self.assertRaisesRegex(IntegrityError,"exceeds total budget"):
                runner.verify_publication(registry_id)
            self.assertNotIn(path,[call.args[0] for call in request.call_args_list])

    def test_served_v2_summary_matching_size_and_hash_still_requires_valid_meaning(self):
        body = self.make()
        supplied = summary.descriptor(body)
        invalid = self.reseal({**body,"financial_settlement":"ESTIMATED"})
        raw = canonical(invalid)
        sha = hashlib.sha256(raw).hexdigest()
        supplied.update(bytes=len(raw),sha256=sha,path="sdv-recovered-performance."+sha+".json")
        served, _ = self.served_summary(body=invalid,descriptor=supplied)
        with patch.object(runner,"_public_get",side_effect=lambda path,limit:served[path]):
            with self.assertRaises(IntegrityError):
                runner.verify_publication(self.registry["registry_id"])

    def test_constructor_recomputes_all14_scores_and_preserves_zero_support(self):
        before = deepcopy(self.records); body = self.make()
        self.assertEqual(body["counts"]["forecasts"], 2)
        self.assertEqual(body["counts"]["scored_grades"], 2)
        self.assertEqual({group["model_key"] for group in body["groups"]}, {"R0", "K0"})
        self.assertTrue(all(len(group["categories"]) == 14 for group in body["groups"]))
        zeroes = [metric for group in body["groups"] for metric in group["categories"] if metric["zero_support_count"]]
        self.assertTrue(zeroes)
        self.assertTrue(all(metric["log_loss_status"] == "ZERO_SUPPORT" and metric["mean_log_loss"] is None for metric in zeroes))
        self.assertEqual(self.records, before)
        self.assertLessEqual(len(canonical(body)), 128*1024)

    def test_readback_proof_clock_spelling_never_changes_its_instant_or_accepts_partial_status(self):
        item = {"branch": self.source["branch"], "head": self.source["commit"],
                "snapshot_ref": self.source["snapshot_ref"], "pointer": {"snapshot_id": self.source["snapshot_sha256"]}}
        proof = {"status": "STRICT_TYPED_AND_REGISTERED_SOURCE_RECOVERY_PASS", "branch": item["branch"],
                 "head": item["head"], "projection_sha256": self.source["projection_sha256"],
                 "completed_at": self.source["recovered_at"].replace("Z", "+00:00")}
        self.assertEqual(summary.source_from_recovery_proof(item, proof), self.source)
        for field, value in (("status", "BYTE_ONLY_PASS"), ("head", "f"*40), ("branch", "records/another")):
            with self.subTest(field=field), self.assertRaisesRegex(IntegrityError, "status or exact requested source head"):
                summary.source_from_recovery_proof(item, {**proof, field: value})

    def test_valid_checksums_cannot_change_samples_models_clocks_or_losses(self):
        original = self.make()
        for change in ("sample", "model", "season", "season_year", "period", "policy_day", "history", "future_results",
                       "admission", "coverage", "clock", "loss", "mean", "duplicate", "trailing_zero", "negative_zero",
                       "binary_mae", "active_grades", "empty_sources", "source_commit_array"):
            wrong = deepcopy(original)
            if change == "sample": wrong["groups"][0]["categories"][0]["n"] += 1
            elif change == "model": wrong["groups"][0]["model_version"] = "unreviewed-model"
            elif change == "season": wrong["groups"][0]["season_type"] = "unverified-phase"
            elif change == "season_year": wrong["groups"][0]["season_ending_year"] = 2100
            elif change == "period": wrong["groups"][0]["period"] = "first_quarter"
            elif change == "policy_day": wrong["groups"][0]["policy_id"] = summary.common.make_policy("v2")["policy_id"]
            elif change == "history": wrong["groups"][0]["history_panel_cutoff"] = "2026-10-24T00:30:00.000000Z"
            elif change == "future_results":
                for group in wrong["groups"]:
                    group["game_date"] = "2026-10-25"
                    group["cycle_ids"] = [value.replace("20261024", "20261025") for value in group["cycle_ids"]]
                for source in wrong["source_shards"]: source["branch"] = source["branch"].replace("20261024", "20261025")
                wrong["coverage"].update(from_game_date="2026-10-25", to_game_date="2026-10-25")
            elif change == "admission": wrong["counts"]["eligible_forecasts"] += 1
            elif change == "coverage": wrong["coverage"]["requested_shards"] += 1
            elif change == "clock": wrong["source_shards"][0]["recovered_at"] = stamp(self.now+timedelta(seconds=1))
            elif change == "loss":
                metric = next(row for row in wrong["groups"][0]["categories"] if row["zero_support_count"])
                metric.update(log_loss_status="FINITE", mean_log_loss=0)
            elif change == "mean": wrong["groups"][0]["categories"][0]["mae"] = float("nan")
            elif change == "trailing_zero": wrong["groups"][0]["categories"][0]["mae"] += "0"
            elif change == "negative_zero": wrong["groups"][0]["categories"][0]["bias"] = "-0"
            elif change == "binary_mae":
                next(row for row in wrong["groups"][0]["categories"] if row["code"] == "DD")["mae"] = "2"
            elif change == "active_grades": wrong["counts"].update(active_grades=3, grades=3)
            elif change == "empty_sources":
                wrong["source_shards"] = []; wrong["groups"] = []
                wrong["counts"] = {key: 0 for key in wrong["counts"]}
                wrong["coverage"].update(requested_shards=0, recovered_shards=0, from_game_date=None, to_game_date=None)
            elif change == "source_commit_array": wrong["source_shards"][0]["commit"] = [wrong["source_shards"][0]["commit"]]
            else: wrong["source_shards"].append(deepcopy(wrong["source_shards"][0]))
            with self.subTest(change=change), self.assertRaises((IntegrityError, ValueError)):
                summary.validate_summary(self.reseal(wrong), now=self.now)

    def test_projection_hash_and_typed_grade_replay_precede_aggregation(self):
        wrong_source = {**self.source, "projection_sha256": "f"*64}
        with self.assertRaisesRegex(IntegrityError, "strict readback fingerprint"):
            summary.make_summary([{"source": wrong_source, "records": self.records}], registry_commit="c"*40,
                registry=self.registry, expected_shards=[self.source["branch"]], as_of=self.now, generated_at=self.now)
        rows = deepcopy(self.records)
        grade_row = next(row for row in rows if public.original_record(row)["schema_version"] == summary.common.GRADE_SCHEMA)
        body = public.original_record(grade_row)
        body["categories"][0]["crps"] = "0"
        body = summary.common.seal({key: value for key, value in body.items() if key != "grade_id"}, "grade_id")
        replacement = public.project_original(LedgerRef.from_record(grade_row["reference"]), body)
        rows[rows.index(grade_row)] = replacement
        with self.assertRaisesRegex(IntegrityError, "original probabilities/outcome"):
            self.make(rows)

    def test_pending_and_partial_coverage_never_become_zero_errors(self):
        rows = [row for row in self.records if public.original_record(row)["schema_version"] != summary.common.GRADE_SCHEMA]
        missing = self.source["branch"][:-1]+"1"
        body = self.make(rows, sorted([self.source["branch"], missing]))
        self.assertEqual(body["coverage"]["status"], "PARTIAL_RECOVERY")
        self.assertEqual(body["coverage"]["unrecovered_shards"], [missing])
        self.assertEqual(body["counts"]["pending_grades"], 2)
        self.assertTrue(all(metric["n"] == 0 and metric["mae"] is None and metric["log_loss_status"] == "UNSCORED"
                            for group in body["groups"] for metric in group["categories"]))

    def test_typed_dnp_correction_keeps_original_history_and_removes_numerical_scores(self):
        # This isolates the aggregate contract after source verification. The
        # invented DNP correction is not a new real-source observation or grade.
        original = deepcopy(self.records)
        rows = deepcopy(self.records)
        old_outcome = next(public.original_record(row) for row in rows
                           if public.original_record(row)["schema_version"] == summary.common.OUTCOME_SCHEMA)
        self.now += timedelta(seconds=1); self.case.fixture.now = self.now
        corrected = {key: value for key, value in old_outcome.items() if key != "outcome_id"}
        corrected.update(status="DNP", primitives=None, minutes=None, minutes_precision=None, categories=[],
            source_observed_at=stamp(self.now), normalized_at=stamp(self.now), correction_revision=2,
            previous_outcome_id=old_outcome["outcome_id"])
        corrected = summary.common.seal(corrected, "outcome_id")
        reference = LedgerRef("outcomes", digest({"invented_dnp": 1}), digest(corrected))
        rows.append(public.project_original(reference, corrected))
        forecasts_by_id = {body["forecast_id"]: body for body in map(public.original_record, self.records)
                           if body["schema_version"] == summary.common.FORECAST_SCHEMA}
        for previous in (body for body in map(public.original_record, self.records)
                         if body["schema_version"] == summary.common.GRADE_SCHEMA):
            grade = forecasts.make_grade(forecasts_by_id[previous["forecast_id"]], corrected, previous=previous)
            rows.append(public.project_original(LedgerRef("grades", digest({"invented_dnp_grade": grade["model_key"]}), digest(grade)), grade))
        body = self.make(rows)
        self.assertEqual(body["counts"]["outcomes"], 2)
        self.assertEqual(body["counts"]["grades"], 4)
        self.assertEqual(body["counts"]["dnp_grades"], 2)
        self.assertEqual(body["counts"]["scored_grades"], 0)
        self.assertEqual(body["counts"]["pending_grades"], 0)
        self.assertTrue(all(metric["n"] == 0 and metric["mae"] is None
                            for group in body["groups"] for metric in group["categories"]))
        self.assertEqual(self.records, original)

    def test_optional_checkpoint_missing_or_future_dated_is_explicit_and_clocks_stay_original(self):
        checkpoint = self.make()
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            missing_descriptor = public.emit_publication(root/"missing", root, now=self.now)
            missing = public.read_publication(root/"missing", missing_descriptor, now=self.now)
            self.assertIsNone(missing["recovered_performance"])
            self.assertIn("No dated archive-recovery", missing["index"]["recovered_performance_error"])
            path = root/summary.CHECKPOINT_PATH
            path.parent.mkdir(parents=True); path.write_bytes(canonical(checkpoint))
            before = self.now-timedelta(seconds=1)
            future_descriptor = public.emit_publication(root/"early", root, now=before)
            future = public.read_publication(root/"early", future_descriptor, now=before)
            self.assertIsNone(future["recovered_performance"])
            self.assertIn("after this build clock", future["index"]["recovered_performance_error"])
            later = self.now+timedelta(days=1)
            descriptor = public.emit_publication(root/"later", root, now=later)
            recovered = public.read_publication(root/"later", descriptor, now=later)
            self.assertEqual(recovered["recovered_performance"], checkpoint)
            self.assertNotEqual(recovered["index"]["generated_at"], checkpoint["generated_at"])
            self.assertEqual(recovered["index"]["counts"]["forecasts"], 0)
            self.assertEqual(recovered["recovered_performance"]["counts"]["forecasts"], 2)

    def test_corrupt_optional_checkpoint_never_erases_valid_rolling_originals(self):
        from multisport_lab import sdv_production_archive as archives
        checkpoint = self.make()
        invalid = deepcopy(checkpoint); invalid["groups"][0]["season_type"] = "unverified-phase"
        invalid = self.reseal(invalid)
        shards = [{"branch": self.source["branch"], "snapshot_ref": self.source["snapshot_ref"]}]
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder); (root/"production").mkdir()
            (root/public.STATE_PATH).write_bytes(canonical({"schema_version": "nba-sdv-production-prepared-publication-v1",
                "registry": self.registry, "shards": shards, "archived_days": []}))
            path = root/summary.CHECKPOINT_PATH; path.parent.mkdir(parents=True)
            for malformed in (b"{truncated", canonical(invalid)):
                path.write_bytes(malformed)
                # Isolate optional-checkpoint control flow. The native original
                # typed store is real; hosted/source registration is an explicit
                # synthetic double and makes no actual-source claim.
                with patch.object(public, "_state_parts", return_value=(shards, [])), \
                        patch.object(archives, "recover_snapshot", return_value=self.case.store), \
                        patch.object(public, "_validate_registered_snapshot"):
                    descriptor = public.emit_publication(root/"site", root, now=self.now, archive=self.case.archive)
                observed = public.read_publication(root/"site", descriptor, now=self.now)
                self.assertIsNone(observed["recovered_performance"])
                self.assertIn("failed validation", observed["index"]["recovered_performance_error"])
                self.assertEqual(observed["index"]["counts"]["forecasts"], 2)
                self.assertEqual(observed["index"]["counts"]["scored_grades"], 2)
                self.assertEqual({digest(row) for row in observed["records"]}, {digest(row) for row in self.records})

    def test_index_v1_and_v2_asset_readback_and_summary_budget(self):
        checkpoint = self.make(); descriptor = summary.descriptor(checkpoint)
        v1, pages = public.make_publication(self.records, now=self.now)
        self.assertEqual(v1["schema_version"], public.INDEX_SCHEMA)
        v2, v2pages = public.make_publication(self.records, now=self.now, recovered_performance=descriptor)
        self.assertEqual(v2["schema_version"], public.INDEX_SCHEMA_V2)
        self.assertEqual(v2pages, pages)
        self.assertEqual(v2["counts"], v1["counts"])
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for page_descriptor, page in zip(v2["pages"], pages): (root/page_descriptor["path"]).write_bytes(canonical(page))
            (root/descriptor["path"]).write_bytes(canonical(checkpoint))
            raw = canonical(v2); sha = hashlib.sha256(raw).hexdigest(); path = "sdv-production."+sha+".json"
            (root/path).write_bytes(raw)
            outer = {"path": path, "sha256": sha, "generated_at": stamp(self.now), "status": public.STATUS, "retained": False, "error": None}
            observed = public.read_publication(root, outer, now=self.now)
            self.assertEqual(observed["recovered_performance"], checkpoint)
            self.assertIn(descriptor["path"], public.publication_asset_paths(root, outer, now=self.now))
            (root/descriptor["path"]).write_bytes(canonical(checkpoint)+b" ")
            with self.assertRaisesRegex(IntegrityError, "asset bytes or clocks"):
                public.read_publication(root, outer, now=self.now)
        with patch.object(summary, "MAX_BYTES", 1), self.assertRaisesRegex(IntegrityError, "128-KiB"):
            summary.validate_summary(checkpoint, now=self.now)
        old_bytes = len(canonical(v1))+sum(len(canonical(page)) for page in pages)
        with patch.object(public, "MAX_TOTAL_BYTES", old_bytes+len(canonical(checkpoint))-1), \
                self.assertRaisesRegex(IntegrityError, "512 MiB"):
            public.make_publication(self.records, now=self.now, recovered_performance=descriptor)


if __name__ == "__main__": unittest.main()
