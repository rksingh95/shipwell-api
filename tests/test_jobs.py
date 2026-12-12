import threading
import time
import unittest

from shipwell.jobs import JobQueue, Worker


class QueueTests(unittest.TestCase):
    def test_jobs_come_out_in_order(self):
        queue = JobQueue()
        ids = [queue.enqueue("x").id for _ in range(3)]
        self.assertEqual([queue.claim().id for _ in range(3)], ids)
        self.assertIsNone(queue.claim())

    def test_concurrent_workers_never_claim_the_same_job(self):
        queue = JobQueue()
        queue._claim_pause = lambda: time.sleep(0.005)
        for _ in range(30):
            queue.enqueue("x")
        claimed, guard = [], threading.Lock()

        def work():
            while True:
                job = queue.claim()
                if job is None:
                    return
                with guard:
                    claimed.append(job.id)

        threads = [threading.Thread(target=work) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(sorted(claimed), list(range(1, 31)))


class WorkerTests(unittest.TestCase):
    def test_successful_job_is_done(self):
        queue = JobQueue()
        seen = []
        worker = Worker(queue)
        worker.register("ping", seen.append)
        job = queue.enqueue("ping", {"n": 1})
        self.assertEqual(worker.drain(), 1)
        self.assertEqual((job.status, seen), ("done", [{"n": 1}]))

    def test_failing_handler_marks_job_failed(self):
        queue = JobQueue()
        worker = Worker(queue)

        def boom(payload):
            raise RuntimeError("smtp down")

        worker.register("mail", boom)
        job = queue.enqueue("mail")
        worker.run_once()
        self.assertEqual(job.status, "failed")
        self.assertIn("smtp down", job.error)

    def test_unknown_kind_fails_instead_of_crashing(self):
        queue = JobQueue()
        job = queue.enqueue("nobody-handles-this")
        Worker(queue).run_once()
        self.assertEqual(job.status, "failed")
        self.assertEqual(queue.counts(), {"failed": 1})


if __name__ == "__main__":
    unittest.main()
