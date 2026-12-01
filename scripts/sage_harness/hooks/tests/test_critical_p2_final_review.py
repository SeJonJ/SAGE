"""Policy 2 product fixtures: no intermediate decision and explicit critical coverage."""
import copy
import unittest

from test_review_blocking_convergence import _Case, _critical, _finding, la, rr


class TestCriticalFinalReview(_Case):
    def _open(self):
        opened = self._run('open', '--risk', self.RISK, '--cycle-stem', 'demo-cycle')
        self.assertEqual(opened.returncode, 0, opened.stderr)
        self.rid = opened.stdout.strip().splitlines()[0]
        self.assertEqual(self._records()[-1]['critical_p2_policy_version'], 2)
        return self.rid

    def _run(self, *args):
        if args and args[0] == 'round' and '--findings-file' in args:
            args = (*args, '--lens-receipts', 'correctness,security')
        return super()._run(*args)

    def _shown_claim(self, finding):
        claim = super()._shown_claim(finding)
        last = [r for r in self._records() if r.get('event') == 'round' and r.get('run_id') == self.rid][-1]
        return claim + '@' + last['record_hash'][:12]

    def carry(self, fid, **changes):
        last = [r for r in self._records() if r.get('event') == 'round'][-1]
        entry = next(e for e in last['receipt']['critical_inventory']['active'] if e['id'] == fid)
        item = _critical(fid, critical_review={'origin': copy.deepcopy(entry['origin'])})
        item.update(changes)
        return item

    def test_two_criticals_then_refute_one_reports_one(self):
        # A wrong immediate ASK would stop the actual CLI before its confirmation input.
        self._open()
        self._ok_round(1, [_critical('A'), _critical('B')])
        self.assertEqual(self._next()[0], 'NEXT: CONTINUE')
        a = self.carry('A', status='refuted', disposition=None,
                       refute=[{'refuter': 'r1', 'verdict': 'refuted', 'reason': 'reproduced safe'},
                               {'refuter': 'r2', 'verdict': 'refuted', 'reason': 'independent proof'}])
        self._ok_round(2, [a, self.carry('B')])
        self.assertEqual(self._next()[0], 'NEXT: ASK kind=CRITICAL_P2 findings=B')
        last = [r for r in self._records() if r.get('event') == 'round'][-1]
        self.assertEqual(last['receipt']['critical_inventory']['terminal'][0]['outcome'], 'refuted')
        self.assertEqual(len(last['receipt']['critical_confirmation']['coverage']), 2)

    def test_critical_pending_does_not_interrupt_p1_rework(self):
        self._open()
        self._ok_round(1, [_critical('A'), _finding('P', 'P1', disposition='fix')])
        self.assertEqual(self._next()[0], 'NEXT: CONTINUE')
        self.assertEqual(self._decide('A', 'fix').returncode, 2)
        self._ok_round(2, [self.carry('A')])
        self.assertEqual(self._next()[0], 'NEXT: CONTINUE')
        self._ok_round(3, [self.carry('A')])
        self.assertEqual(self._next()[0], 'NEXT: ASK kind=CRITICAL_P2 findings=A')

    def test_missing_carried_critical_is_refused_even_when_latest_is_empty(self):
        self._open()
        self._ok_round(1, [_critical('A'), _finding('P', 'P1')])
        self.assertEqual(self._next()[0], 'NEXT: CONTINUE')
        missing = self._round(2, [])
        self.assertEqual(missing.returncode, 2)
        self.assertIn('missing carried critical', missing.stderr)
        counts = self._run('round', '--run-id', self.rid, '--iteration', '2',
                           '--found', '0', '--survived', '0', '--accepted', '0')
        self.assertEqual(counts.returncode, 2)
        self.assertEqual(len([r for r in self._records() if r.get('event') == 'round']), 1)

    def test_new_critical_does_not_extend_confirmation(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        self._ok_round(2, [self.carry('A'), _critical('C')])
        self.assertEqual(self._next()[0], 'NEXT: ASK kind=CRITICAL_P2 findings=A,C')
        self.assertIn('C origin=', self._next()[1])
        self.assertIn('new/first review', self._next()[1])
        self.assertEqual(self._round(3, [self.carry('A'), self.carry('C')]).returncode, 2)

    def test_new_p1_resets_confirmation_window(self):
        self.profile['pdca']['review_loop']['max_cycle_rounds'] = {'L2': 10, 'L3': 10}
        self._write_profile()
        self._open()
        self._ok_round(1, [_critical('A')])
        self._ok_round(2, [self.carry('A'), _finding('P', 'P1')])
        self.assertEqual(self._next()[0], 'NEXT: CONTINUE')
        self._ok_round(3, [self.carry('A')])
        self.assertEqual(self._next()[0], 'NEXT: CONTINUE')
        self._ok_round(4, [self.carry('A')])
        self.assertEqual(self._next()[0], 'NEXT: ASK kind=CRITICAL_P2 findings=A')

    def test_partial_decision_keeps_other_pending_and_blocks_round(self):
        self._open()
        self._ok_round(1, [_critical('A'), _critical('B')])
        self._ok_round(2, [self.carry('A'), self.carry('B')])
        self.assertEqual(self._decide('A', 'accept').returncode, 0)
        self.assertEqual(self._next()[0], 'NEXT: ASK kind=CRITICAL_P2 findings=B')
        self.assertEqual(self._round(3, [self.carry('A'), self.carry('B')]).returncode, 2)
        self.assertEqual(self._close('CONVERGED_RESIDUAL').returncode, 2)
        self.assertEqual(self._decide('B', 'accept').returncode, 0)
        self.assertEqual(self._next()[0], 'NEXT: STOP result=APPROVED reason=CONVERGED_RESIDUAL')
        self.assertEqual(self._close('CONVERGED_RESIDUAL').returncode, 0)

    def test_reclassification_needs_distinct_evidenced_majority(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        a = self.carry('A', critical=False, critical_category=None)
        for votes in ([], [{'refuter': 'r1', 'verdict': 'noncritical', 'reason': 'e'},
                           {'refuter': 'r2', 'verdict': 'uncertain', 'reason': 'e'}],
                      [{'refuter': 'r1', 'verdict': 'noncritical', 'reason': 'e'},
                       {'refuter': 'r1', 'verdict': 'noncritical', 'reason': 'e'}],
                      [{'refuter': 'r1', 'verdict': 'noncritical', 'reason': ''}]):
            a['critical_review'].update(classification_votes=votes, reason='classification evidence')
            self.assertEqual(self._round(2, [a]).returncode, 2)
        a['critical_review']['classification_votes'] = [
            {'refuter': 'r1', 'verdict': 'noncritical', 'reason': 'bounded impact'}]
        self._ok_round(2, [a])
        self.assertEqual(self._next()[0], 'NEXT: STOP result=APPROVED reason=CONVERGED_RESIDUAL')
        self.assertEqual(self._records()[-1]['survived_by_severity']['P2'], 1)

    def test_changed_claim_and_foreign_origin_cannot_erase_old_finding(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        self.assertEqual(self._round(2, [self.carry('A', claim='different claim')]).returncode, 2)
        other = self.carry('A')
        other['critical_review']['origin']['origin_run_id'] = 'another-run'
        self.assertEqual(self._round(2, [other]).returncode, 2)
        self.assertEqual(self._round(2, [_critical('A')]).returncode, 2)

    def test_incomplete_round_cannot_be_confirmation_or_zero_survivor_approval(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        self._ok_round(2, [self.carry('A', refute_pending=True)])
        self.assertEqual(self._next()[0], 'NEXT: CONTINUE')
        a = self.carry('A', status='refuted', disposition=None,
                       refute=[{'refuter': 'r1', 'verdict': 'refuted', 'reason': 'proof'}])
        self._ok_round(3, [a], unexplored=[{'lens': 'security', 'reason': 'timeout'}])
        self.assertEqual(self._next()[0], 'NEXT: CONTINUE')

    def test_cap_before_confirmation_preserves_pending_blocked_close(self):
        self.profile['pdca']['review_loop']['max_iterations'] = {'L2': 1, 'L3': 1}
        self._write_profile()
        self._open()
        self._ok_round(1, [_critical('A')])
        self.assertEqual(self._next()[0], 'NEXT: STOP result=BLOCKED reason=BUDGET_ITER')
        self.assertEqual(self._close('BUDGET_ITER', result='BLOCKED').returncode, 0)
        self.assertEqual(la.critical_state(self._records(), self.rid)['pending'], ['A'])

    def test_source_sidecar_hash_is_rechecked_by_locked_writer(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        a = self.carry('A')
        from pathlib import Path
        source = self._records()[-1]['sidecar']['path']
        Path(self.root, source).write_text('{}')
        result = self._round(2, [a])
        self.assertEqual(result.returncode, 2)
        self.assertIn('hash mismatch', result.stderr)

    def test_audit_only_reader_rejects_missing_coverage_and_forged_confirmation(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        self._ok_round(2, [self.carry('A')])
        records = self._records()
        self.assertEqual(la.loop_verdict(records, self.rid, {}, 'L3')['reason'], 'CRITICAL_P2')
        for field in ('critical_inventory', 'critical_confirmation'):
            damaged = copy.deepcopy(records)
            del damaged[-1]['receipt'][field]
            self.assertNotEqual(la.loop_verdict(damaged, self.rid, {}, 'L3')['action'], 'ASK')
            self.assertFalse(la.convergence(damaged, self.rid)['converged'])
        damaged = copy.deepcopy(records[:2])
        damaged[-1]['receipt']['critical_confirmation']['complete'] = True
        self.assertEqual(la.loop_verdict(damaged, self.rid, {}, 'L3')['reason'], 'INVALID_CRITICAL_RECEIPT')

    def test_unknown_policy_version_is_refused(self):
        self._open()
        records = self._records()
        records[0]['critical_p2_policy_version'] = 99
        self.assertEqual(la.loop_verdict(records, self.rid, {}, 'L3')['action'], 'STOP')
        with self.assertRaises(la.AuditWriteError):
            la.open_loop(self.root, 'L3', critical_p2_policy_version=99)


    def test_missing_configured_refuter_is_not_a_majority(self):
        self.profile['pdca']['review_loop']['refuters'] = 2
        self._write_profile()
        self._open()
        self._ok_round(1, [_critical('A')])
        a = self.carry('A', status='refuted', disposition=None,
                       refute=[{'refuter': 'r1', 'verdict': 'refuted', 'reason': 'proof'}])
        self.assertEqual(self._round(2, [a]).returncode, 2)

    def test_fix_authority_survives_position_move_and_same_cycle_run(self):
        self.profile['pdca']['review_loop']['max_iterations'] = {'L2': 3, 'L3': 3}
        self._write_profile()
        self._open()
        self._ok_round(1, [_critical('A')])
        self._ok_round(2, [self.carry('A')])
        self.assertEqual(self._decide('A', 'fix').returncode, 0)
        self._ok_round(3, [self.carry('A', line=11, disposition='fix')])
        self.assertEqual(la.critical_state(self._records(), self.rid)['fix'], ['A'])
        self.assertFalse(la.convergence(self._records(), self.rid)['converged'])
        old_rid = self.rid
        carry = self.carry('A', line=12, disposition='fix')
        # A permitted budget stop retains the precise authority for the next run.
        self.assertEqual(self._close('BUDGET_ITER', result='BLOCKED').returncode, 0)
        self._open()
        self._ok_round(1, [carry])
        state = la.critical_state(self._records(), self.rid)
        self.assertEqual(state['fix'], ['A'])
        self.assertEqual(state['decisions'][0]['run_id'], old_rid)

    def test_legacy_inventory_seeds_exact_origins_without_reusing_authority(self):
        old = la.open_loop(self.root, 'L3', cfg=self.profile['pdca']['review_loop'],
                           cycle_stem='demo-cycle')
        doc = rr.validate({'schema': rr.SCHEMA, 'run_id': old, 'iteration': 1,
                           'findings': [_critical('A')]})
        derived = rr.derive(doc)
        ref = rr.store(self.root, doc)
        la.record_round(self.root, old, 1, sidecar=ref, **derived)
        la.close_loop(self.root, old, 'BLOCKED', 'BUDGET_TOK', 1)
        self._open()
        refused = self._round(1, [])
        self.assertEqual(refused.returncode, 2)
        self.assertIn('missing carried critical', refused.stderr)
        origin = {'cycle_stem': 'demo-cycle', 'origin_run_id': old,
                  'origin_sidecar_sha256': ref['sha256'], 'origin_finding_id': 'A',
                  'original_claim_sha256': rr.claim_sha256('claim of A')}
        item = _critical('A', critical_review={'origin': origin})
        from pathlib import Path
        original = Path(self.root, ref['path']).read_bytes()
        Path(self.root, ref['path']).write_text('{}')
        self.assertEqual(self._round(1, [item]).returncode, 2)
        Path(self.root, ref['path']).write_bytes(original)
        self._ok_round(1, [item])
        self.assertEqual(self._next()[0], 'NEXT: CONTINUE')
        self._ok_round(2, [self.carry('A')])
        self.assertEqual(self._next()[0], 'NEXT: ASK kind=CRITICAL_P2 findings=A')

    def test_extra_round_after_iteration_budget_is_refused(self):
        self.profile['pdca']['review_loop']['max_iterations'] = {'L2': 1, 'L3': 1}
        self._write_profile()
        self._open()
        self._ok_round(1, [_critical('A')])
        self.assertEqual(self._round(2, [self.carry('A')]).returncode, 2)

    def test_zero_survivors_with_missing_lens_is_not_approval(self):
        self._open()
        doc = rr.validate({'schema': rr.SCHEMA, 'run_id': self.rid, 'iteration': 1, 'findings': []})
        ref = rr.store(self.root, doc)
        derived = rr.derive(doc)
        receipt = rr.critical_receipt(self._records(), self.rid, doc, ref,
                                      la.run_policy(self._records(), self.rid), ['correctness'])
        la.record_round(self.root, self.rid, 1, sidecar=ref, receipt=receipt,
                        lens_receipts=['correctness'], **{k: v for k, v in derived.items() if k != 'receipt'})
        self.assertEqual(self._next()[0], 'NEXT: CONTINUE')
        self.assertEqual(self._close('CONVERGED').returncode, 2)

    def test_audit_reader_rejects_unrecorded_carried_decision(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        self._ok_round(2, [self.carry('A')])
        records = copy.deepcopy(self._records())
        entry = records[-1]['receipt']['critical_inventory']['active'][0]
        entry['decision'] = {'choice': 'accept', 'finding_id': 'A',
                             'claim_sha256': entry['claim_sha256'], 'origin': entry['origin']}
        self.assertFalse(la.convergence(records, self.rid)['converged'])
        self.assertNotEqual(la.loop_verdict(records, self.rid, {}, 'L3')['result'], 'APPROVED')

    def test_locked_writer_rejects_stale_inventory_after_concurrent_discovery(self):
        self._open()
        self._ok_round(1, [_critical('A'), _finding('P', 'P1')])
        records = self._records()
        doc = rr.validate({'schema': rr.SCHEMA, 'run_id': self.rid, 'iteration': 2,
                           'findings': [self.carry('A'), _finding('P', 'P1')]})
        ref = rr.store(self.root, doc)
        derived = rr.derive(doc)
        receipt = rr.critical_receipt(records, self.rid, doc, ref,
                                      la.run_policy(records, self.rid), ['correctness', 'security'])
        self._ok_round(2, [self.carry('A'), _critical('B'), _finding('P', 'P1')])
        with self.assertRaisesRegex(la.AuditWriteError, 'missing carried critical'):
            la.record_round(self.root, self.rid, 2, sidecar=ref, receipt=receipt,
                            lens_receipts=['correctness', 'security'],
                            **{k: v for k, v in derived.items() if k != 'receipt'})

    def test_fast_minimum_and_cycle_cap_do_not_get_waived(self):
        cfg = self.profile['pdca']['review_loop']
        cfg['max_cycle_rounds'] = {'L2': 5, 'L3': 5}
        self.rid = la.open_loop(self.root, 'L3', cfg=cfg, cycle_stem='demo-cycle',
                                fast_minimum_rounds=3, critical_p2_policy_version=2)
        self._ok_round(1, [_critical('A')])
        self._ok_round(2, [self.carry('A')])
        self.assertEqual(self._next()[0], 'NEXT: CONTINUE')
        self._ok_round(3, [self.carry('A')])
        self.assertEqual(self._next()[0], 'NEXT: ASK kind=CRITICAL_P2 findings=A')

    def test_cycle_cap_before_confirmation_allows_only_blocked_close(self):
        self.profile['pdca']['review_loop']['max_cycle_rounds'] = {'L2': 1, 'L3': 1}
        self._write_profile()
        self._open()
        self._ok_round(1, [_critical('A')])
        self.assertIn('NEXT: ASK kind=CYCLE_CAP', self._next()[0])
        self.assertEqual(self._close('CYCLE_CAP', result='APPROVED').returncode, 2)
        self.assertEqual(self._close('CYCLE_CAP', result='BLOCKED').returncode, 0)

    def test_same_iteration_stale_final_snapshot_cannot_be_decided(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        self._ok_round(1, [self.carry('A')])
        old_hash = self._records()[-1]['record_hash']
        claim = rr.claim_sha256('claim of A')
        self.assertEqual(self._decide('A', 'fix').returncode, 0)
        self._ok_round(1, [self.carry('A')])
        with self.assertRaises(la.AuditWriteError):
            la.record_decision(self.root, self.rid, 'critical_p2', 'accept', 'stale', 'sejon',
                               finding_id='A', expected_round_hash=old_hash,
                               expected_claim_sha256=claim)
        self.assertEqual(la.critical_state(self._records(), self.rid)['fix'], ['A'])

    def test_invalid_policy_and_incomplete_evidence_cannot_be_approved_directly(self):
        self._open()
        self._ok_round(1, [], unexplored=[{'lens': 'security', 'reason': 'timeout'}])
        with self.assertRaises(la.AuditWriteError):
            la.close_loop(self.root, self.rid, 'APPROVED', 'CONVERGED', 1)
        records = copy.deepcopy(self._records())
        records[0]['critical_p2_policy_version'] = 99
        self.assertFalse(la.convergence(records, self.rid)['converged'])

    def test_stale_combined_claim_token_cannot_answer_a_new_final_snapshot(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        self._ok_round(2, [self.carry('A')])
        old_token = self._shown_claim('A')
        self.assertEqual(self._decide('A', 'fix').returncode, 0)
        self._ok_round(2, [self.carry('A', preexisting=True, exposure='touched')])
        self.assertEqual(self._next()[0], 'NEXT: ASK kind=CRITICAL_P2 findings=A')
        stale = self._run('decide', '--run-id', self.rid, '--finding', 'A', '--claim', old_token,
                          '--accept', '--reason', 'stale user answer', '--decided-by', 'sejon')
        self.assertEqual(stale.returncode, 2)
        self.assertEqual(self._decide('A', 'accept').returncode, 0)

    def test_live_cycle_cannot_open_another_policy2_run_to_bypass_final_ask(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        self._ok_round(2, [self.carry('A')])
        refused = self._run('open', '--risk', 'L3', '--cycle-stem', 'demo-cycle')
        self.assertEqual(refused.returncode, 2)
        self.assertEqual(len([r for r in self._records() if r.get('event') == 'loop_open']), 1)

    def test_next_run_before_first_round_displays_carried_critical(self):
        self.profile['pdca']['review_loop']['max_iterations'] = {'L2': 1, 'L3': 1}
        self._write_profile()
        self._open()
        self._ok_round(1, [_critical('A')])
        self.assertEqual(self._close('BUDGET_ITER', result='BLOCKED').returncode, 0)
        self._open()
        state = la.critical_state(self._records(), self.rid)
        self.assertEqual(state['pending'], ['A'])
        self.assertIn('claim of A', self._next()[1])

    def test_audit_summary_and_integrity_reject_missing_policy2_receipt(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        records = copy.deepcopy(self._records())
        del records[-1]['receipt']['critical_inventory']
        restamped = []
        for record in records:
            restamped.append(la._stamp_record(restamped, record))
        self.assertFalse(la.summarize_records(restamped, [])['runs'][self.rid]['clean'])
        self.assertIn('loop_audit.critical_policy_invalid',
                      [d['code'] for d in la.integrity_from_records(restamped, [])])

    def test_forged_approved_close_fails_audit_only_consumers(self):
        from sage import ci_authority as ci
        import json
        self._open()
        self._ok_round(1, [_critical('A')])
        self._ok_round(2, [self.carry('A')])
        records = copy.deepcopy(self._records())
        records.append({'event': 'loop_close', 'run_id': self.rid, 'result': 'APPROVED',
                        'reason': 'CONVERGED', 'iterations': 2})
        stamped = []
        for record in records:
            stamped.append(la._stamp_record(stamped, record))
        self.assertTrue(la.critical_receipt_issues(stamped, self.rid))
        self.assertFalse(la.summarize_records(stamped, [])['runs'][self.rid]['clean'])
        core = ci._trusted_gate_modules()[0]
        close, issue = ci._loop_run_binding(
            {'cycle_stem': 'demo-cycle', 'loop_audit': '\n'.join(json.dumps(r) for r in stamped)},
            'Loop-Run: ' + self.rid, core)
        self.assertIsNone(close)
        self.assertIsNotNone(issue)

    def test_authorized_fix_has_distinct_verified_terminal_evidence(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        self._ok_round(2, [self.carry('A')])
        self.assertEqual(self._decide('A', 'fix').returncode, 0)
        item = self.carry('A', status='fixed', disposition=None)
        item['critical_review']['resolution'] = {
            'change': 'app.py:10 corrected under the exact recorded fix authority',
            'verification': [{'refuter': 'r1', 'verdict': 'verified',
                              'reason': 'Independent regression command passed; defect no longer reproduces'}]}
        self._ok_round(3, [item])
        terminal = self._records()[-1]['receipt']['critical_inventory']['terminal']
        self.assertEqual(terminal[0]['outcome'], 'fixed')
        self.assertEqual(terminal[0]['decision']['choice'], 'fix')
        self.assertEqual(self._next()[0], 'NEXT: STOP result=APPROVED reason=CONVERGED')
        self.assertEqual(self._close('CONVERGED').returncode, 0)
        self.assertEqual(la.critical_receipt_issues(self._records(), self.rid), [])

    def test_fixed_requires_exact_authority_and_complete_verification_quorum(self):
        self.profile['pdca']['review_loop']['refuters'] = 2
        self._write_profile()
        self._open()
        self._ok_round(1, [_critical('A')])
        self._ok_round(2, [self.carry('A')])
        item = self.carry('A', status='fixed', disposition=None)
        votes = [{'refuter': 'v1', 'verdict': 'verified', 'reason': 'Regression command passed'},
                 {'refuter': 'v2', 'verdict': 'verified', 'reason': 'Independent reproduction passed'}]
        item['critical_review']['resolution'] = {'change': 'Corrected app.py under user authority',
                                                  'verification': votes}
        self.assertEqual(self._round(3, [item]).returncode, 2)
        self.assertEqual(self._decide('A', 'fix').returncode, 0)
        for invalid_votes in (votes[:1], [votes[0], {**votes[1], 'verdict': 'uncertain'}],
                              [votes[0], votes[0]], [votes[0], {**votes[1], 'reason': ''}]):
            invalid = copy.deepcopy(item)
            invalid['critical_review']['resolution']['verification'] = invalid_votes
            self.assertEqual(self._round(3, [invalid]).returncode, 2)
        blank = copy.deepcopy(item)
        blank['critical_review']['resolution']['change'] = ''
        self.assertEqual(self._round(3, [blank]).returncode, 2)
        changed_scope = copy.deepcopy(item)
        changed_scope.update(preexisting=True, exposure='touched')
        self.assertEqual(self._round(3, [changed_scope]).returncode, 2)
        self.assertEqual(rr.derive(rr.validate({'schema': rr.SCHEMA, 'run_id': self.rid,
                         'iteration': 3, 'findings': [item]}))['survived'], 1)
        self._ok_round(3, [item])
        records = self._records()
        self.assertEqual(la.critical_receipt_issues(records, self.rid), [])
        corrupted = copy.deepcopy(records)
        del corrupted[-1]['receipt']['critical_inventory']['terminal'][0]['resolution']
        self.assertTrue(la.critical_receipt_issues(corrupted, self.rid))

    def test_false_budget_close_is_rejected_but_valid_terminal_evidence_survives(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        with self.assertRaises(la.AuditWriteError):
            la.close_loop(self.root, self.rid, 'BLOCKED', 'BUDGET_TOK', 1)
        self._ok_round(2, [self.carry('A')])
        self.assertEqual(self._decide('A', 'accept').returncode, 0)
        self.assertEqual(self._close('CONVERGED_RESIDUAL').returncode, 0)
        self.assertEqual(la.critical_receipt_issues(self._records(), self.rid), [])
        self.assertTrue(la.summarize_records(self._records(), [])['runs'][self.rid]['clean'])

    def test_invalid_prior_cycle_close_cannot_be_hidden_by_a_new_policy2_run(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        self._ok_round(2, [self.carry('A')])
        records = copy.deepcopy(self._records())
        records.append({'event': 'loop_close', 'run_id': self.rid, 'result': 'APPROVED',
                        'reason': 'CONVERGED', 'iterations': 2})
        records.append({'event': 'loop_open', 'run_id': 'rl-followup', 'risk': 'L3',
                        'cfg': self.profile['pdca']['review_loop'], 'cycle_stem': 'demo-cycle',
                        'critical_p2_policy_version': 2})
        stamped = []
        for record in records:
            stamped.append(la._stamp_record(stamped, record))
        self.assertTrue(la.critical_receipt_issues(stamped, 'rl-followup'))
        self.assertEqual(la.loop_verdict(stamped, 'rl-followup',
                         self.profile['pdca']['review_loop'], 'L3')['action'], 'STOP')
        self.assertFalse(la.summarize_records(stamped, [])['runs']['rl-followup']['clean'])

    def test_forged_early_accept_decision_cannot_authorize_residual_close(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        last = self._records()[-1]
        entry = last['receipt']['critical_inventory']['active'][0]
        la._append(la.audit_path(self.root), {
            'event': 'decision', 'run_id': self.rid, 'kind': 'critical_p2', 'choice': 'accept',
            'finding_id': 'A', 'claim_sha256': entry['claim_sha256'], 'origin': entry['origin'],
            'category': entry['category'], 'sidecar_sha256': last['sidecar']['sha256'],
            'iteration': 1, 'round_hash': last['record_hash'],
            'reason': 'forged early answer', 'decided_by': 'fixture'})
        self.assertTrue(la.critical_receipt_issues(self._records(), self.rid))
        self.assertEqual(self._close('CONVERGED_RESIDUAL').returncode, 2)
        self.assertFalse(la.summarize_records(self._records(), [])['runs'][self.rid]['clean'])

    def test_audit_decision_must_match_the_pending_final_snapshot_and_category(self):
        self._open()
        self._ok_round(1, [_critical('A'), _critical('B')])
        first_hash = self._records()[-1]['record_hash']
        self._ok_round(2, [self.carry('A'), self.carry('B')])
        self.assertEqual(self._decide('A', 'accept').returncode, 0)
        records = self._records()
        valid = copy.deepcopy(records[-1])
        self.assertEqual(la.critical_receipt_issues(records, self.rid), [])
        for change in ({'round_hash': first_hash}, {'category': 'silent_data_corruption'},
                       {'origin': {**valid['origin'], 'origin_run_id': 'another-run'}},
                       {'claim_sha256': 'f' * 64}, {'choice': 'unknown'},
                       {'reason': ''}, {'sidecar_sha256': 'f' * 64}):
            altered = copy.deepcopy(records)
            altered[-1].update(change)
            self.assertTrue(la.critical_receipt_issues(altered, self.rid), change)
        duplicate = records + [copy.deepcopy(valid)]
        self.assertTrue(la.critical_receipt_issues(duplicate, self.rid))
        self.assertEqual(self._decide('B', 'accept').returncode, 0)
        self.assertEqual(la.critical_receipt_issues(self._records(), self.rid), [])

    def test_audit_cycle_extension_is_bound_to_the_actual_cap_question(self):
        self.profile['pdca']['review_loop']['max_cycle_rounds'] = {'L2': 1, 'L3': 1}
        self._write_profile()
        self._open()
        records = self._records()
        early = {'event': 'decision', 'run_id': self.rid, 'kind': 'cycle_cap', 'choice': 'continue',
                 'extend': 2, 'reason': 'premature extension', 'decided_by': 'fixture',
                 'cycle_stem': 'demo-cycle', 'cycle_rounds': 0, 'cap_before': 1, 'cap_after': 3}
        self.assertTrue(la.critical_receipt_issues(records + [early], self.rid))
        self._ok_round(1, [_critical('A')])
        la.record_decision(self.root, self.rid, 'cycle_cap', 'continue', 'authorized extension',
                           'sejon', extend=2)
        self.assertEqual(la.critical_receipt_issues(self._records(), self.rid), [])

    def test_live_critical_inventory_cannot_be_hidden_by_zero_or_missing_counts(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        records = copy.deepcopy(self._records())
        records[-1]['survived'] = 0
        records[-1]['survived_by_severity'] = {'P0': 0, 'P1': 0, 'P2': 0, 'P3': 0}
        records.append({'event': 'loop_close', 'run_id': self.rid, 'result': 'APPROVED',
                        'reason': 'CONVERGED', 'iterations': 1})
        stamped = []
        for record in records:
            stamped.append(la._stamp_record(stamped, record))
        self.assertTrue(la.critical_receipt_issues(stamped, self.rid))
        self.assertFalse(la.summarize_records(stamped, [])['runs'][self.rid]['clean'])
        for field in ('refute_pending', 'unexplored'):
            malformed = copy.deepcopy(self._records())
            malformed[-1]['receipt'][field] = None
            malformed[-1]['receipt']['critical_confirmation'][field] = None
            malformed[-1]['receipt']['critical_confirmation']['eligible'] = False
            self.assertTrue(la.critical_receipt_issues(malformed, self.rid))

    def test_noncritical_terminal_remains_a_surviving_p2_in_audit_counts(self):
        self._open()
        self._ok_round(1, [_critical('A')])
        item = self.carry('A', critical=False, critical_category=None)
        item['critical_review'].update(reason='Bounded impact is ordinary P2',
            classification_votes=[{'refuter': 'r1', 'verdict': 'noncritical', 'reason': 'Evidence of bounded impact'}])
        self._ok_round(2, [item])
        records = copy.deepcopy(self._records())
        self.assertEqual(records[-1]['survived_by_severity']['P2'], 1)
        self.assertEqual(la.critical_receipt_issues(records, self.rid), [])
        records[-1]['survived'] = 0
        records[-1]['survived_by_severity']['P2'] = 0
        records[-1]['receipt']['residual'] = 0
        records.append({'event': 'loop_close', 'run_id': self.rid, 'result': 'APPROVED',
                        'reason': 'CONVERGED', 'iterations': 2})
        stamped = []
        for record in records:
            stamped.append(la._stamp_record(stamped, record))
        self.assertTrue(la.critical_receipt_issues(stamped, self.rid))
        self.assertFalse(la.convergence(stamped, self.rid)['converged'])
        self.assertFalse(la.summarize_records(stamped, [])['runs'][self.rid]['clean'])

    def _assert_non_surviving_terminal_count(self, outcome):
        self._open()
        self._ok_round(1, [_critical('A')])
        self._ok_round(2, [self.carry('A')])
        self.assertEqual(self._decide('A', 'fix').returncode, 0)
        if outcome == 'fixed':
            item = self.carry('A', status='fixed', disposition=None)
            item['critical_review']['resolution'] = {
                'change': 'Changed the authorized defect', 'verification': [
                    {'refuter': 'v1', 'verdict': 'verified', 'reason': 'Controlled regression passed'}]}
        else:
            item = self.carry('A', status='refuted', disposition=None,
                              refute=[{'refuter': 'r1', 'verdict': 'refuted', 'reason': 'Defect disproved by reproduction'}])
        self._ok_round(3, [item])
        records = copy.deepcopy(self._records())
        self.assertEqual(records[-1]['receipt']['critical_inventory']['terminal'][0]['outcome'], outcome)
        records[-1]['survived'] = 1
        records[-1]['survived_by_severity']['P2'] = 1
        self.assertTrue(la.critical_receipt_issues(records, self.rid))

    def test_refuted_terminal_requires_a_non_surviving_finding(self):
        self._assert_non_surviving_terminal_count('refuted')

    def test_fixed_terminal_requires_a_non_surviving_finding(self):
        self._assert_non_surviving_terminal_count('fixed')

    def test_fix_and_residual_count_sum_cannot_exceed_survivors(self):
        self._open()
        self._ok_round(1, [_finding('P', 'P2', disposition='residual')])
        records = copy.deepcopy(self._records())
        self.assertEqual(la.critical_receipt_issues(records, self.rid), [])
        records[-1]['accepted'] = 1
        self.assertTrue(la.critical_receipt_issues(records, self.rid))

    def _terminal_sibling_and_authorized_survivor(self):
        self._open()
        self._ok_round(1, [_critical('A'), _critical('B')])
        a = self.carry('A', status='refuted', disposition=None,
                       refute=[{'refuter': 'r1', 'verdict': 'refuted', 'reason': 'Independent reproduction disproves A'}])
        self._ok_round(2, [a, self.carry('B')])
        self.assertEqual(self._next()[0], 'NEXT: ASK kind=CRITICAL_P2 findings=B')
        self.assertEqual(self._decide('B', 'fix').returncode, 0)

    def test_terminal_sibling_does_not_prevent_changed_impact_final_judgment(self):
        self._terminal_sibling_and_authorized_survivor()
        missing = self._round(3, [])
        self.assertEqual(missing.returncode, 2)
        self.assertIn('missing carried critical', missing.stderr)
        self._ok_round(3, [self.carry('B', preexisting=True, exposure='touched')])
        self.assertEqual(self._next()[0], 'NEXT: ASK kind=CRITICAL_P2 findings=B')
        last = self._records()[-1]['receipt']
        self.assertTrue(last['critical_confirmation']['complete'])
        self.assertEqual(last['critical_inventory']['terminal'], [])
        self.assertEqual([c['origin']['origin_finding_id'] for c in last['critical_confirmation']['coverage']], ['B'])
        self.assertEqual(la.critical_receipt_issues(self._records(), self.rid), [])
        self.assertEqual(self._decide('B', 'accept').returncode, 0)
        self.assertEqual(self._close('CONVERGED_RESIDUAL').returncode, 0)

    def test_terminal_sibling_does_not_extend_new_critical_final_judgment(self):
        self._terminal_sibling_and_authorized_survivor()
        self._ok_round(3, [self.carry('B'), _critical('C')])
        self.assertEqual(self._next()[0], 'NEXT: ASK kind=CRITICAL_P2 findings=C')
        last = self._records()[-1]['receipt']
        self.assertTrue(last['critical_confirmation']['complete'])
        self.assertEqual(last['critical_inventory']['terminal'], [])
        self.assertEqual([c['origin']['origin_finding_id'] for c in last['critical_confirmation']['coverage']], ['B', 'C'])
        self.assertEqual(la.critical_receipt_issues(self._records(), self.rid), [])


if __name__ == '__main__':
    unittest.main()
