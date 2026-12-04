"""#50 termination and explicit nonapproval cancellation regressions."""
import copy
import json
import os
import sys
import subprocess
import unittest
from unittest import mock
from pathlib import Path

from test_review_blocking_convergence import _Case, la, _critical
import fast_cycle_audit as fa
import review_rounds as rr


class TestTerminationContext(_Case):
    RISK = 'L2'

    def _open(self):
        self.rid = la.open_loop(self.root, self.RISK,
            cfg=copy.deepcopy(self.profile['pdca']['review_loop']),
            cycle_stem='demo-cycle', critical_p2_policy_version=2)
        return self.rid

    def test_partial_lenses_at_cap_can_close_in_enforce(self):
        cfg = self.profile['pdca']['review_loop']
        cfg['max_iterations']['L2'] = 1
        cfg['termination_enforce'] = 'enforce'
        self._write_profile()
        self._open()
        self._ok_round(1, [])
        self.assertIn('STOP result=BLOCKED reason=BUDGET_ITER', self._next()[0])
        result = self._close('BUDGET_ITER', result='BLOCKED')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(la.audit_summary(self.root)['runs'][self.rid]['clean'])
        self._open()

    def test_threshold_edits_do_not_change_policy2_verdict_or_close(self):
        cfg = self.profile['pdca']['review_loop']
        cfg['max_iterations']['L2'] = 1
        cfg['termination_enforce'] = 'enforce'
        self._write_profile()
        self._open()
        self._ok_round(1, [])
        cfg['max_iterations']['L2'] = 9
        cfg['budget_tokens']['L2'] = 1
        self._write_profile()
        self.assertIn('STOP result=BLOCKED reason=BUDGET_ITER', self._next()[0])
        result = self._close('BUDGET_ITER', result='BLOCKED')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_incomplete_reason_names_missing_lenses(self):
        self._open()
        self._ok_round(1, [])
        _line, diagnostic = self._next()
        self.assertIn('lenses_missing', diagnostic)
        self.assertNotIn('--findings-file', diagnostic)

    def test_false_budget_iter_and_approval_are_refused(self):
        self.profile['pdca']['review_loop']['termination_enforce'] = 'enforce'
        self._write_profile()
        self._open()
        self._ok_round(1, [])
        self.assertEqual(self._close('BUDGET_ITER', result='BLOCKED').returncode, 2)
        self.assertEqual(self._close('CONVERGED').returncode, 2)


class TestUserStop(_Case):
    def _abort(self, **changes):
        args = dict(reason='requirements changed', confirmed_by='test-user', confirm='USER_STOPPED')
        args.update(changes)
        return la.abort_loop(self.root, self.rid, **args)

    def test_cli_zero_round_stop_is_not_approval_and_reopens(self):
        self._open()
        result = self._run('abort', '--run-id', self.rid, '--reason', 'stop requested',
                           '--confirmed-by', 'test-user', '--confirm', 'USER_STOPPED')
        self.assertEqual(result.returncode, 0, result.stderr)
        closed = self._records()[-1]
        self.assertEqual((closed['result'], closed['reason'], closed['iterations']),
                         ('BLOCKED', 'USER_STOPPED', 0))
        self.assertEqual(closed['cancellation']['last_event_hash'], la._record_hash(self._records()[0]))
        self.assertNotIn('reviewer_actual', closed)
        self.assertEqual(la._live_review_opens(self._records()), [])
        self.assertTrue(la.audit_summary(self.root)['runs'][self.rid]['clean'])
        self.assertIn('stop requested', self._run('show').stdout)
        self._open()

    def test_all_policy_stops_preserve_actual_rounds_and_reject_later_activity(self):
        for mode in (None, 'all', 'blocking'):
            with self.subTest(mode=mode):
                self.profile['pdca']['review_loop']['converge_on'] = mode or 'all'
                self._open()
                la.record_round(self.root, self.rid, 1, 1, 1, 0, tokens=17)
                self._abort()
                self.assertEqual(self._records()[-1]['iterations'], 1)
                with self.assertRaises(la.AuditWriteError): self._abort()
                with self.assertRaises(la.AuditWriteError):
                    la.record_round(self.root, self.rid, 2, 0, 0, 0)
                with self.assertRaises(la.AuditWriteError):
                    la.close_loop(self.root, self.rid, 'BLOCKED', 'BUDGET_ITER', 1)
                with self.assertRaises(la.AuditWriteError):
                    la.record_decision(self.root,self.rid,'cycle_cap','continue','r','u',extend=1)
        self.assertEqual(sum(r.get('tokens', 0) for r in self._records()), 51)

    def test_required_fields_and_normal_close_cannot_create_cancellation(self):
        self._open()
        for fields in ({'reason':''}, {'reason':'   '}, {'confirmed_by':' '}, {'confirm':'wrong'}):
            with self.subTest(fields=fields), self.assertRaises(la.AuditWriteError): self._abort(**fields)
        with self.assertRaises(la.AuditWriteError):
            la.close_loop(self.root,self.rid,'BLOCKED','USER_STOPPED',0)
        self.assertEqual(len(self._records()),1)

    def test_legacy_unsequenced_prefix_stays_valid_after_real_append(self):
        self._open()
        la.record_round(self.root,self.rid,1,1,1,0)
        records=self._records()
        for r in records:
            for name in ('seq','chain_version','prev_hash','record_hash'): r.pop(name,None)
        Path(la.audit_path(self.root)).write_text(''.join(json.dumps(r)+'\n' for r in records))
        self._abort()
        entry=la.audit_summary(self.root)['runs'][self.rid]
        self.assertIsNone(entry['seq_ok'])
        self.assertTrue(entry['chain_ok'])
        self.assertTrue(entry['clean'])
        self.assertNotIn('seq',self._records()[-1])

    def test_tampered_cancellation_is_rejected_in_every_reader(self):
        self._open()
        self._abort()
        records=self._records()
        for fields in ({'result':'APPROVED'}, {'reason':'BUDGET_ITER'},
                       {'cancellation':{}}, {'iterations':True}):
            changed=copy.deepcopy(records)
            changed[-1].update(fields)
            changed[-1]['record_hash']=la._record_hash(changed[-1])
            entry=la.summarize_records(changed,[])['runs'][self.rid]
            self.assertFalse(entry['clean'])
            self.assertTrue(entry['terminal_contract_issues'])
            with self.assertRaises(la.AuditWriteError): la._live_review_opens(changed)
            from sage.ci_authority import _critical_policy_evidence
            self.assertTrue(_critical_policy_evidence(changed,self.rid,la))

    def test_broken_chain_and_seq_refuse_without_append(self):
        self._open()
        path=Path(la.audit_path(self.root))
        records=self._records();records[0]['seq']=2
        records[0]['record_hash']=la._record_hash(records[0])
        path.write_text(json.dumps(records[0])+'\n')
        before=path.read_bytes()
        with self.assertRaises(la.AuditWriteError): self._abort()
        self.assertEqual(path.read_bytes(),before)

    def test_public_writer_refuses_old_active_runtime_even_without_cli(self):
        from sage import asset_paths
        self._open()
        active=Path(asset_paths.hooks_dir(self.root))
        (active/'runtime').mkdir(parents=True)
        (active/'runtime/run_hook.py').write_text('# old runtime\n')
        for name in ('loop_audit.py','fast_cycle_audit.py'):
            (active/'runtime'/name).write_text('# old runtime\n')
        before=Path(la.audit_path(self.root)).read_bytes()
        with self.assertRaisesRegex(la.AuditWriteError,'upgrade|compatible'):
            self._abort()
        self.assertEqual(Path(la.audit_path(self.root)).read_bytes(),before)


class TestFastStop(_Case):
    def setUp(self):
        super().setUp()
        import fast_cycle_audit
        self.fa = fast_cycle_audit
        self.fast = self.fa.open_fast(self.root, cycle_stem='demo-cycle', actual_risk='L3',
            fast_review_level='L2',reason='urgent',minimum_rounds=2,
            lenses=['correctness','security'],profile_hash='a'*64,plan_hash_open='b'*64)

    def _open_review(self, lenses=None, **kw):
        self.rid = la.open_loop(self.root,'L3',cycle_stem='demo-cycle',lenses=lenses,**kw)
        return self.rid

    def test_live_review_prevents_fast_abort_without_writing_either_terminal(self):
        self._open_review(['correctness','security'])
        before=Path(self.fa.audit_path(self.root)).read_bytes()
        with self.assertRaisesRegex(la.AuditWriteError,'review-loop abort'):
            self.fa.abort_fast(self.root,self.fast,reason='stop',stage='review',actual_risk='L3')
        self.assertEqual(Path(self.fa.audit_path(self.root)).read_bytes(),before)
        la.abort_loop(self.root,self.rid,reason='stop',confirmed_by='user',confirm='USER_STOPPED')
        self.fa.abort_fast(self.root,self.fast,reason='stop',stage='review',actual_risk='L3')
        self.assertTrue(self.fa.audit_summary(self.root)['runs'][self.fast]['terminal'])

    def test_open_requires_exact_explicit_fast_lenses_and_snapshots_minimum(self):
        for lenses in (None,['correctness'],['security','correctness']):
            with self.subTest(lenses=lenses), self.assertRaises(la.AuditWriteError):
                self._open_review(lenses)
        self._open_review(['correctness','security'])
        self.assertEqual(self._records()[-1]['fast_minimum_rounds'],2)

    def test_expected_id_open_after_fast_terminal_is_refused(self):
        self.fa.abort_fast(self.root,self.fast,reason='stop',stage='review',actual_risk='L3')
        with self.assertRaises(la.AuditWriteError):
            self._open_review(['correctness','security'],expected_fast_run_id=self.fast)
        self.assertEqual(la.read_records(self.root),[])

    def test_normal_fast_close_also_rejects_new_live_review(self):
        self.fa.record_review(self.root,self.fast,loop_run_id='old',actual_risk='L3',rounds=2,
            lens_receipts_hash='c'*64,plan_hash_before_review='b'*64,result='APPROVED')
        self._open_review(['correctness','security'])
        with self.assertRaises(la.AuditWriteError):
            self.fa.close_fast(self.root,self.fast,loop_run_id='old',actual_risk='L3',
                plan_hash_final='b'*64,report_path='report.md')

    def test_damaged_loop_file_does_not_mean_no_live_review(self):
        path=Path(la.audit_path(self.root));path.parent.mkdir(exist_ok=True)
        path.write_text('{broken\n')
        with self.assertRaises(la.AuditWriteError):
            self.fa.abort_fast(self.root,self.fast,reason='stop',stage='review',actual_risk='L3')

    def test_damaged_fast_file_does_not_mean_standard_open(self):
        with Path(self.fa.audit_path(self.root)).open('a') as out: out.write('{broken\n')
        with self.assertRaises(la.AuditWriteError):
            self._open_review(['correctness','security'])


class TestPolicy2Recovery(_Case):
    def _open(self):
        self.rid=la.open_loop(self.root,self.RISK,cfg=copy.deepcopy(self.profile['pdca']['review_loop']),
            cycle_stem='demo-cycle',critical_p2_policy_version=2)
        return self.rid

    def _run(self,*args):
        if args and args[0]=='round' and '--findings-file' in args:
            args=(*args,'--lens-receipts','correctness,security')
        return super()._run(*args)

    def _abort(self):
        return la.abort_loop(self.root,self.rid,reason='user stop',confirmed_by='user',confirm='USER_STOPPED')

    def test_critical_carry_survives_zero_round_stop_and_cap_is_not_reset(self):
        from test_review_blocking_convergence import _critical
        self.profile['pdca']['review_loop']['max_cycle_rounds']={'L2':1,'L3':1}
        self._write_profile();self._open();self._ok_round(1,[_critical('C')])
        self._abort();self._open();self._abort();self._open()
        self.assertEqual(la.critical_state(self._records(),self.rid)['pending'],['C'])
        self.assertEqual(la.run_cycle_state(self._records(),self.rid)['rounds'],1)
        self.assertIn('ASK kind=CYCLE_CAP',self._next()[0])
        self.assertEqual(self._round(1,[]).returncode,2)
        self._abort()
        self.assertTrue(la.audit_summary(self.root)['runs'][self.rid]['clean'])

    def test_missing_source_file_does_not_prevent_nonapproval_stop(self):
        self._open();self._ok_round(1,[])
        Path(self.root,'side-1.json').unlink()
        self._abort()
        self.assertTrue(la.audit_summary(self.root)['runs'][self.rid]['clean'])

    def test_final_critical_ask_can_be_stopped_without_accepting(self):
        from test_review_blocking_convergence import _critical
        self._open();self._ok_round(1,[_critical('C')])
        last=[r for r in self._records() if r.get('event')=='round'][-1]
        origin=last['receipt']['critical_inventory']['active'][0]['origin']
        self._ok_round(2,[_critical('C',critical_review={'origin':origin})])
        self.assertIn('ASK kind=CRITICAL_P2',self._next()[0])
        self._abort()
        self.assertEqual(la.critical_state(self._records(),self.rid)['pending'],['C'])
        self.assertEqual([r for r in self._records() if r.get('event')=='decision'],[])

    def test_all_lenses_with_unexplored_at_cap_has_honest_blocked_exit(self):
        self.profile['pdca']['review_loop']['max_iterations']['L3']=1
        self.profile['pdca']['review_loop']['termination_enforce']='enforce'
        self._write_profile();self._open();self._ok_round(1,[],unexplored=[{'lens':'security','reason':'timeout'}])
        self.assertIn('STOP result=BLOCKED reason=BUDGET_ITER',self._next()[0])
        self.assertIn('unexplored',self._next()[1])
        result=self._close('BUDGET_ITER',result='BLOCKED')
        self.assertEqual(result.returncode,0,result.stderr)

    def test_snapshot_early_policy_both_directions_and_disclosure(self):
        from test_review_blocking_convergence import _finding
        cfg=self.profile['pdca']['review_loop']
        cfg['early_completion']={'enabled':True,'minimum_completed_rounds':1}
        self._write_profile()
        self.rid=la.open_loop(self.root,self.RISK,cfg=copy.deepcopy(cfg),cycle_stem='demo-cycle',
            critical_p2_policy_version=2,fast_minimum_rounds=2)
        self._ok_round(1,[_finding('P','P3')])
        cfg['early_completion']={'enabled':False}
        cfg['max_iterations']['L3']=2
        self._write_profile()
        result=self._run('close','--run-id',self.rid,'--result','APPROVED',
            '--reason','USER_AUTHORIZED_EARLY','--iterations','1',
            '--authorization-reason','accept residual','--confirmed-by','user',
            '--confirm','USER_AUTHORIZED_EARLY')
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(self._records()[-1]['configured_max_iterations'],10)
        self.assertTrue(la.audit_summary(self.root)['runs'][self.rid]['clean'])

    def test_append_short_write_and_fsync_failure_never_report_success(self):
        from unittest import mock
        self._open()
        path=Path(la.audit_path(self.root));before=path.read_bytes()
        with mock.patch.object(la,'_write_once',return_value=1):
            with self.assertRaises(la.AuditWriteError): self._abort()
        self.assertEqual(path.read_bytes(),before)
        original=la.os.fsync;calls=[]
        def fail_once(fd):
            calls.append(fd)
            if len(calls)==1: raise OSError('fsync failure')
            return original(fd)
        with mock.patch.object(la.os,'fsync',side_effect=fail_once):
            with self.assertRaises(la.AuditWriteError): self._abort()
        self.assertEqual(path.read_bytes(),before)

    def test_compact_removes_only_valid_stopped_runs(self):
        import compact_reentry
        self._open();self._abort()
        la.open_loop(self.root,'L2',cycle_stem='other-cycle')
        opens=compact_reentry._open_runs(self._records())
        self.assertEqual([r['cycle_stem'] for r in opens],['other-cycle'])


class TestLockOrdering(_Case):
    def setUp(self):
        _Case.setUp(self)
        import fast_cycle_audit
        self.fa = fast_cycle_audit
        self.fast = self.fa.open_fast(self.root, cycle_stem='demo-cycle', actual_risk='L3',
            fast_review_level='L2',reason='urgent',minimum_rounds=2,
            lenses=['correctness','security'],profile_hash='a'*64,plan_hash_open='b'*64)
    _open_review = TestFastStop._open_review
    def test_open_first_blocks_fast_abort_and_close_under_real_locks(self):
        import threading
        from concurrent.futures import ThreadPoolExecutor
        from unittest import mock
        for terminal in ('abort','close'):
            with self.subTest(terminal=terminal):
                entered=threading.Event();release=threading.Event()
                original=la._fast_open_context
                if terminal=='close':
                    self.fa.record_review(self.root,self.fast,loop_run_id='old',actual_risk='L3',rounds=2,
                        lens_receipts_hash='c'*64,plan_hash_before_review='b'*64,result='APPROVED')
                def paused(*args,**kw):
                    entered.set()
                    if not release.wait(5): raise RuntimeError('test release timeout')
                    return original(*args,**kw)
                def finish():
                    if terminal=='abort':
                        return self.fa.abort_fast(self.root,self.fast,reason='stop',stage='review',actual_risk='L3')
                    return self.fa.close_fast(self.root,self.fast,loop_run_id='old',actual_risk='L3',
                        plan_hash_final='b'*64,report_path='report.md')
                with mock.patch.object(la,'_fast_open_context',side_effect=paused):
                    with ThreadPoolExecutor(2) as pool:
                        opened=pool.submit(self._open_review,['correctness','security'])
                        self.assertTrue(entered.wait(5))
                        closed=pool.submit(finish)
                        release.set();opened.result(timeout=5)
                        with self.assertRaises(la.AuditWriteError): closed.result(timeout=5)
                la.abort_loop(self.root,self.rid,reason='stop',confirmed_by='u',confirm='USER_STOPPED')

    def test_terminal_first_rejects_expected_id_open_without_deadlock(self):
        import threading
        from concurrent.futures import ThreadPoolExecutor
        from unittest import mock
        entered=threading.Event();release=threading.Event();original=self.fa._append
        def paused(*args,**kw):
            entered.set()
            if not release.wait(5): raise RuntimeError('test release timeout')
            return original(*args,**kw)
        with mock.patch.object(self.fa,'_append',side_effect=paused):
            with ThreadPoolExecutor(2) as pool:
                closed=pool.submit(self.fa.abort_fast,self.root,self.fast,reason='stop',stage='review',actual_risk='L3')
                self.assertTrue(entered.wait(5))
                opened=pool.submit(self._open_review,['correctness','security'],expected_fast_run_id=self.fast)
                release.set();closed.result(timeout=5)
                with self.assertRaises(la.AuditWriteError): opened.result(timeout=5)
        self.assertEqual(la.read_records(self.root),[])


class TestWriteCompatibility(_Case):
    def test_new_install_assets_allow_api_and_legacy_sentinel_still_wins(self):
        import shutil
        from sage import asset_paths,_resources
        self._open()
        current=Path(asset_paths.hooks_dir(self.root))
        for base in (current,):
            shutil.copytree(_resources.hooks_src_dir(),base,ignore=shutil.ignore_patterns('tests','__pycache__'))
        la.abort_loop(self.root,self.rid,reason='stop',confirmed_by='user',confirm='USER_STOPPED')
        self._open()
        legacy=Path(asset_paths.legacy_hooks_dir(self.root))/'runtime'
        legacy.mkdir(parents=True)
        (legacy/'run_hook.py').write_text('# old sentinel')
        with self.assertRaisesRegex(la.AuditWriteError,'upgrade'):
            la.abort_loop(self.root,self.rid,reason='stop',confirmed_by='u',confirm='USER_STOPPED')

    def test_manifest_missing_runtime_and_wrong_executing_module_are_rejected(self):
        from sage.review_abort_compat import require_compatible_abort
        self._open()
        with self.assertRaises(ValueError): require_compatible_abort(self.root,__file__,1)
        path=Path(self.root,'docs/sage_harness/.manifest.json');path.parent.mkdir(parents=True)
        path.write_text('{}')
        with self.assertRaisesRegex(la.AuditWriteError,'upgrade'):
            la.abort_loop(self.root,self.rid,reason='stop',confirmed_by='u',confirm='USER_STOPPED')
        self.assertEqual(len(self._records()),1)

    def test_large_valid_audit_not_limited_by_readonly_four_mib_cap(self):
        self._open()
        records=self._records();records[0]['padding']='x'*(4*1024*1024+1)
        records[0]['record_hash']=la._record_hash(records[0])
        Path(la.audit_path(self.root)).write_text(json.dumps(records[0])+'\n')
        la.abort_loop(self.root,self.rid,reason='stop',confirmed_by='u',confirm='USER_STOPPED')
        self.assertEqual(self._records()[-1]['reason'],'USER_STOPPED')


class TestCancellationRobustness(_Case):
    def test_malformed_legacy_recorded_receipt_refuses_abort(self):
        self._open()
        la.record_round(self.root,self.rid,1,0,0,0,receipt={})
        with self.assertRaises(la.AuditWriteError):
            la.abort_loop(self.root,self.rid,reason='stop',confirmed_by='u',confirm='USER_STOPPED')

    def test_repeated_policy2_stops_remain_bounded_and_keep_clean_history(self):
        import time
        cfg=self.profile['pdca']['review_loop']
        started=time.monotonic()
        for _ in range(12):
            self.rid=la.open_loop(self.root,self.RISK,cfg=cfg,cycle_stem='demo-cycle',critical_p2_policy_version=2)
            la.abort_loop(self.root,self.rid,reason='stop',confirmed_by='u',confirm='USER_STOPPED')
        self.assertTrue(la.audit_summary(self.root)['runs'][self.rid]['clean'])
        self.assertLess(time.monotonic()-started,4)


class TestStandaloneRuntime(_Case):
    def test_engine_free_reader_works_but_abort_requires_package(self):
        import subprocess,sys
        self._open()
        runtime=Path(la.__file__).parent
        code = "import sys\nsys.path[:0]=" + repr([str(runtime), str(runtime.parent)]) + "\n" + """
import loop_audit as la
root=sys.argv[1]
assert la.audit_summary(root)['file_ok']
before=open(la.audit_path(root),'rb').read()
try:
    la.abort_loop(root,sys.argv[2],reason='stop',confirmed_by='u',confirm='USER_STOPPED')
except la.AuditWriteError:
    pass
else:
    raise AssertionError('package-free abort allowed')
assert open(la.audit_path(root),'rb').read()==before
"""
        result=subprocess.run([sys.executable,'-I','-S','-c',code,self.root,self.rid],
            cwd=self.root,text=True,capture_output=True,timeout=10)
        self.assertEqual(result.returncode,0,result.stderr)


class TestQAFixes(_Case):
    def test_invalid_manifest_with_valid_active_assets_refuses_without_write(self):
        import shutil
        from sage import _resources,asset_paths
        self._open()
        shutil.copytree(_resources.hooks_src_dir(),asset_paths.hooks_dir(self.root),ignore=shutil.ignore_patterns('tests','__pycache__'))
        path=Path(self.root,'docs/sage_harness/.manifest.json');path.parent.mkdir(parents=True);path.write_text('{}')
        before=Path(la.audit_path(self.root)).read_bytes()
        with self.assertRaises(la.AuditWriteError):
            la.abort_loop(self.root,self.rid,reason='stop',confirmed_by='u',confirm='USER_STOPPED')
        self.assertEqual(Path(la.audit_path(self.root)).read_bytes(),before)

    def test_invalid_event_order_and_unknown_event_refuse_without_write(self):
        for kind in ('order','unknown'):
            with self.subTest(kind=kind):
                self._open();la.record_round(self.root,self.rid,1,0,0,0)
                mine=[r for r in self._records() if r['run_id']==self.rid]
                if kind=='order':mine.reverse()
                else:mine[-1]['event']='unexpected_event'
                records=[]
                for r in mine:
                    for k in ('seq','chain_version','prev_hash','record_hash'):r.pop(k,None)
                    records.append(la._stamp_record(records,r))
                path=Path(la.audit_path(self.root));path.write_text(''.join(json.dumps(r)+'\n' for r in records))
                before=path.read_bytes()
                with self.assertRaises(la.AuditWriteError):
                    la.abort_loop(self.root,self.rid,reason='stop',confirmed_by='u',confirm='USER_STOPPED')
                self.assertEqual(path.read_bytes(),before)
                with self.assertRaises(la.AuditWriteError):la._live_review_opens(records)


class TestReviewRework(_Case):
    def _run(self,*args):
        if args and args[0]=='round' and '--findings-file' in args:
            args=(*args,'--lens-receipts','correctness,security')
        return super()._run(*args)

    def test_close_user_stopped_points_to_abort_without_opening_that_reason(self):
        self._open()
        result=self._run('close','--run-id',self.rid,'--result','BLOCKED','--reason','USER_STOPPED','--iterations','0')
        self.assertEqual(result.returncode,2)
        self.assertIn('sage review-loop abort',result.stderr)
        self.assertEqual(len(self._records()),1)

    def _policy_open(self):
        self.rid=la.open_loop(self.root,self.RISK,cfg=copy.deepcopy(self.profile['pdca']['review_loop']),cycle_stem='demo-cycle',critical_p2_policy_version=2)

    def _stop(self):
        return la.abort_loop(self.root,self.rid,reason='stop requested',confirmed_by='fixture-user',confirm='USER_STOPPED')

    def _fast(self):
        return fa.open_fast(self.root,cycle_stem='demo-cycle',actual_risk='L3',fast_review_level='L3',reason='fixture',minimum_rounds=1,lenses=['correctness','security'],profile_hash='a'*64,plan_hash_open='b'*64)

    def test_carried_critical_round_can_stop_and_replay_with_full_prefix(self):
        self._policy_open();self._ok_round(1,[_critical('C')])
        origin=self._records()[-1]['receipt']['critical_inventory']['active'][0]['origin']
        self._stop();self._policy_open()
        self._ok_round(1,[_critical('C',critical_review={'origin':origin})])
        self.assertEqual(la.critical_receipt_issues(self._records(),self.rid),[])
        self._stop()
        self.assertTrue(la.audit_summary(self.root)['runs'][self.rid]['clean'])
        self.assertEqual(la._live_review_opens(self._records()),[])
        self.assertEqual(la.critical_state(self._records(),self.rid)['pending'],['C'])

    def test_new_legacy_cancellation_always_requires_its_canonical_chain(self):
        self._open();records=self._records()
        for k in ('seq','chain_version','prev_hash','record_hash'):records[0].pop(k,None)
        Path(la.audit_path(self.root)).write_text(json.dumps(records[0])+'\n')
        self._stop();good=self._records()
        self.assertTrue(la.summarize_records(good,[])['runs'][self.rid]['clean'])
        for fields in (('chain_version',),('prev_hash',),('record_hash',),('chain_version','prev_hash','record_hash')):
            changed=copy.deepcopy(good)
            for field in fields:changed[-1].pop(field,None)
            state=la.summarize_records(changed,[])['runs'][self.rid]
            self.assertFalse(state['clean'],fields)
            self.assertTrue(state['terminal_contract_issues'])
            with self.assertRaises(la.AuditWriteError):la._live_review_opens(changed)

    def test_show_and_ledger_reject_bad_cancellation_without_normal_label_or_traceback(self):
        self._open();self._stop();good=self._records()
        for cancellation in ({},'bad',None):
            changed=copy.deepcopy(good);changed[-1]['cancellation']=cancellation
            changed[-1]['record_hash']=la._record_hash(changed[-1])
            Path(la.audit_path(self.root)).write_text(''.join(json.dumps(r)+'\n' for r in changed))
            for args in (('show',),('ledger','render','--cycle-stem','demo-cycle')):
                result=self._run(*args)
                self.assertEqual(result.returncode,2,result.stdout+result.stderr)
                self.assertNotIn('Traceback',result.stderr)
                self.assertNotIn('사유=None',result.stdout)
                self.assertTrue(la.integrity_issues(self.root))

    def test_ledger_preserves_cancellation_reason_and_confirmer(self):
        self._open();self._stop()
        ledger=rr.build_ledger(self.root,self._records(),'demo-cycle')
        self.assertEqual(ledger['closes'][0]['cancellation']['reason'],'stop requested')
        self.assertEqual(ledger['closes'][0]['cancellation']['confirmed_by'],'fixture-user')
        result=self._run('ledger','render','--cycle-stem','demo-cycle')
        self.assertEqual(result.returncode,0,result.stderr)
        for text in ('USER_STOPPED','stop requested','fixture-user'):self.assertIn(text,result.stdout)

    @unittest.skipUnless(hasattr(os,'symlink'),'symlink required')
    def test_fast_terminal_rejects_leaf_link_without_os_nofollow(self):
        rid=self._fast();target=Path(self.root,'outside.jsonl');target.write_text('')
        Path(la.audit_path(self.root)).symlink_to(target)
        before=Path(fa.audit_path(self.root)).read_bytes()
        with mock.patch.object(la.os,'O_NOFOLLOW',0,create=True):
            with self.assertRaises(la.AuditWriteError):fa.abort_fast(self.root,rid,reason='stop',stage='review',actual_risk='L3')
        self.assertEqual(Path(fa.audit_path(self.root)).read_bytes(),before)

    @unittest.skipUnless(hasattr(os,'symlink'),'symlink required')
    def test_fast_terminal_rejects_parent_link_before_new_loop_lock(self):
        rid=self._fast();directory=Path(self.root,'.sage');moved=Path(self.root,'other-audit');directory.rename(moved);directory.symlink_to(moved,target_is_directory=True)
        before={p.name:p.read_bytes() for p in moved.iterdir() if p.is_file()}
        with self.assertRaises(la.AuditWriteError):fa.abort_fast(self.root,rid,reason='stop',stage='review',actual_risk='L3')
        self.assertEqual({p.name:p.read_bytes() for p in moved.iterdir() if p.is_file()},before)

    @unittest.skipUnless(hasattr(os,'mkfifo'),'POSIX FIFO required')
    def test_fast_terminal_fifo_is_refused_without_holding_loop_lock_indefinitely(self):
        rid=self._fast();os.mkfifo(la.audit_path(self.root))
        runtime=Path(la.__file__).parent
        code='import sys;sys.path[:0]='+repr([str(runtime.parent),str(runtime)])+';import fast_cycle_audit as fa;exec('+repr("try:\n fa.abort_fast(sys.argv[1],sys.argv[2],reason='stop',stage='review',actual_risk='L3')\nexcept fa.AuditWriteError:\n sys.exit(2)\n")+')'
        try:
            result=subprocess.run([sys.executable,'-I','-c',code,self.root,rid],cwd=self.root,capture_output=True,text=True,timeout=2)
        except subprocess.TimeoutExpired:self.fail('FIFO blocked before regular-file validation')
        self.assertEqual(result.returncode,2,result.stderr)
        self.assertFalse(fa.audit_summary(self.root)['runs'][rid]['terminal'])


class LocaleRework(_Case):
 def test_invalid_cancellation_names_the_run_in_both_cli_languages(self):
  repo=Path(la.__file__).resolve().parents[4]
  self._open();la.abort_loop(self.root,self.rid,reason='fixture stop',confirmed_by='fixture-user',confirm='USER_STOPPED')
  records=self._records();records[-1]['cancellation']={};records[-1]['record_hash']=la._record_hash(records[-1])
  Path(la.audit_path(self.root)).write_text(''.join(json.dumps(r)+'\n' for r in records))
  for lang in ('ko','en'):
   with self.subTest(lang=lang):
    result=subprocess.run([sys.executable,'-m','sage','--lang',lang,'review-loop','show','--root',self.root],cwd=repo,capture_output=True,text=True,timeout=10)
    self.assertEqual(result.returncode,2)
    self.assertIn(self.rid,result.stderr)
    self.assertNotIn('message_key=',result.stderr)

if __name__ == '__main__':
    import unittest
    unittest.main()
