import unittest
import numpy as np
from src.pathology import CaseModel, simulate, evaluate, K

class TestPolicy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dev=simulate(400,42,'dev'); cls.test=simulate(122,43,'test',exact=True); cls.models={m:CaseModel(cls.dev,m) for m in [2,3,4,5]}
    def test_counts(self):
        self.assertEqual(len(self.test),400); self.assertEqual(self.test.patient_id.nunique(),122); self.assertFalse(set(self.test.patient_id)&set(self.dev.patient_id))
    def test_joint_and_transitions(self):
        m=self.models[3]; self.assertAlmostEqual(m.joint.sum(),1)
        for j in range(3):
            b=m.branches(m.root,j); self.assertAlmostEqual(sum(p for _,p in b),1); self.assertAlmostEqual(sum(p*m.stats(s)[0] for s,p in b),m.stats(m.root)[0])
    def test_full_evidence_order_invariance(self):
        m=self.models[3]; x=[0,1,3]; self.assertEqual(m.run(x,[0,1,2],'all')[0],m.run(x,[2,0,1],'all')[0])
    def test_stop_and_budget(self):
        for name,param in [('lookahead',.01),('greedy',.01),('confidence',.15),('all',0)]:
            p=evaluate(self.test,self.models,name,param); self.assertTrue(((p.n_used>=1)&(p.n_used<=p.n_available)).all()); self.assertTrue(p.probability.between(0,1).all()); self.assertTrue(all(len(set(t.split(',')))==n for t,n in zip(p.trace,p.n_used)))
    def test_unrevealed_score_cannot_change_first_action(self):
        m=self.models[3]; a=m.run([0,0,0],[0,1,2],'lookahead',.01); b=m.run([3,3,3],[0,1,2],'lookahead',.01); self.assertEqual(a[2][0],b[2][0])
    def test_label_not_policy_input(self):
        a=evaluate(self.test,self.models,'lookahead',.01); changed=self.test.copy(); changed['label']=1-changed['label']; b=evaluate(changed,self.models,'lookahead',.01); self.assertTrue(a.drop(columns='label').equals(b.drop(columns='label')))
    def test_lookahead_objective(self):
        m=self.models[3]; s=(0,-1,-1); self.assertLessEqual(m.plan(s,.01,2)[0],m.plan(s,.01,1)[0]+1e-12)
if __name__=='__main__': unittest.main()
