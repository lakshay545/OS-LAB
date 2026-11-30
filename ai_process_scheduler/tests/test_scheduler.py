import unittest
from app.scheduler import fcfs, sjf, priority_scheduling, round_robin, run_all

WORKLOAD = [
    {"pid":"P1","arrival_time":0,"burst_time":5,"priority":2},
    {"pid":"P2","arrival_time":1,"burst_time":3,"priority":1},
    {"pid":"P3","arrival_time":2,"burst_time":1,"priority":3},
]

class SchedulerTests(unittest.TestCase):
    def test_fcfs_metrics(self):
        result=fcfs(WORKLOAD)
        self.assertEqual(result["averages"]["waiting_time"], 3.33)
        self.assertEqual(result["averages"]["turnaround_time"], 6.33)
    def test_all_algorithms_complete_every_process(self):
        for result in run_all(WORKLOAD,2).values():
            self.assertEqual(len(result["processes"]),3)
            self.assertTrue(all(p["completion_time"] > 0 for p in result["processes"]))
    def test_round_robin_quantum_validation(self):
        with self.assertRaises(ValueError):
            round_robin(WORKLOAD,0)
    def test_sjf_and_priority_return_gantt(self):
        self.assertTrue(sjf(WORKLOAD)["gantt"])
        self.assertTrue(priority_scheduling(WORKLOAD)["gantt"])

if __name__=="__main__":
    unittest.main()
