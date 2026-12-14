
import unittest
from datetime import date
from decimal import Decimal

import abc_painting_contractors_system as system
import reports


class TestCustomerJobHistory(unittest.TestCase):

    def setUp(self):
        """Create independent records for each test."""

        self.customer = system.Customer(
            1000,
            "Sarah",
            "Johnson",
            "765-555-0101",
            "sarah@example.com",
            "123 Main Street"
        )

        self.otherCustomer = system.Customer(
            1001,
            "James",
            "Wilson",
            "765-555-0102",
            "james@example.com",
            "456 Oak Street"
        )

        self.painter = system.Employee(
            1000,
            "John",
            "Smith",
            "765-555-0201",
            "Painter",
            Decimal("25.00")
        )

        self.otherPainter = system.Employee(
            1001,
            "Mike",
            "Brown",
            "765-555-0202",
            "Painter",
            Decimal("30.00")
        )

        self.referenceDate = date(2026, 12, 14)

    def createJob(
        self,
        jobID=101,
        projectName="Living Room Painting",
        painters=None,
        startDate="2026-12-01",
        completionDate="2026-12-05",
        customerID=None
    ):
        """Create a sample painting project."""

        if painters is None:
            painters = [self.painter]

        return system.PaintingJob(
            jobID,
            projectName,
            painters,
            startDate,
            completionDate,
            customerID
        )

    # Customer history tests

    def test_new_customer_has_empty_history(self):
        self.assertEqual(
            self.customer.jobList,
            []
        )

    def test_add_job_to_customer(self):
        job = self.createJob()

        self.customer.addJob(job)

        self.assertEqual(
            len(self.customer.jobList),
            1
        )

    def test_job_receives_customer_id(self):
        job = self.createJob()

        self.customer.addJob(job)

        self.assertEqual(
            job.customerID,
            self.customer.customerID
        )

    def test_history_contains_original_job_object(self):
        job = self.createJob()

        self.customer.addJob(job)

        self.assertIs(
            self.customer.jobList[0],
            job
        )

    def test_add_multiple_jobs(self):
        firstJob = self.createJob(jobID=101)
        secondJob = self.createJob(jobID=102)

        self.customer.addJob(firstJob)
        self.customer.addJob(secondJob)

        self.assertEqual(
            len(self.customer.jobList),
            2
        )

    def test_duplicate_job_object_not_added(self):
        job = self.createJob()

        self.customer.addJob(job)
        self.customer.addJob(job)

        self.assertEqual(
            len(self.customer.jobList),
            1
        )

    def test_customer_histories_are_independent(self):
        job = self.createJob()

        self.customer.addJob(job)

        self.assertEqual(
            len(self.customer.jobList),
            1
        )

        self.assertEqual(
            len(self.otherCustomer.jobList),
            0
        )

    def test_multiple_customers_have_separate_jobs(self):
        firstJob = self.createJob(jobID=101)
        secondJob = self.createJob(jobID=102)

        self.customer.addJob(firstJob)
        self.otherCustomer.addJob(secondJob)

        self.assertEqual(
            self.customer.jobList,
            [firstJob]
        )

        self.assertEqual(
            self.otherCustomer.jobList,
            [secondJob]
        )

    # PaintingJob tests

    def test_job_id_is_preserved(self):
        job = self.createJob(jobID=105)

        self.assertEqual(job.job_id, 105)

    def test_project_name_is_preserved(self):
        job = self.createJob(
            projectName="Garage Painting"
        )

        self.assertEqual(
            job.project_name,
            "Garage Painting"
        )

    def test_job_dates_are_preserved(self):
        job = self.createJob(
            startDate="2026-12-20",
            completionDate="2026-12-23"
        )

        self.assertEqual(
            job.start_date,
            "2026-12-20"
        )

        self.assertEqual(
            job.completion_date,
            "2026-12-23"
        )

    def test_customer_id_in_constructor(self):
        job = self.createJob(customerID=1000)

        self.assertEqual(
            job.customerID,
            1000
        )

    def test_single_painter_assignment(self):
        job = self.createJob()

        self.assertEqual(
            job.painterList,
            [self.painter]
        )

    def test_multiple_painter_assignment(self):
        job = self.createJob(
            painters=[
                self.painter,
                self.otherPainter
            ]
        )

        self.assertEqual(
            len(job.painterList),
            2
        )

        self.assertIn(
            self.painter,
            job.painterList
        )

        self.assertIn(
            self.otherPainter,
            job.painterList
        )

    def test_painter_list_is_copied(self):
        assignedPainters = [
            self.painter,
            self.otherPainter
        ]

        job = self.createJob(
            painters=assignedPainters
        )

        assignedPainters.clear()

        self.assertEqual(
            len(job.painterList),
            2
        )

    # Reports integration tests

    def test_completed_job_status(self):
        job = self.createJob(
            startDate="2026-12-01",
            completionDate="2026-12-05"
        )

        self.assertEqual(
            reports.getJobStatus(
                job,
                self.referenceDate
            ),
            "Completed"
        )

    def test_upcoming_job_status(self):
        job = self.createJob(
            startDate="2026-12-20",
            completionDate="2026-12-23"
        )

        self.assertEqual(
            reports.getJobStatus(
                job,
                self.referenceDate
            ),
            "Upcoming"
        )

    def test_in_progress_job_status(self):
        job = self.createJob(
            startDate="2026-12-10",
            completionDate="2026-12-18"
        )

        self.assertEqual(
            reports.getJobStatus(
                job,
                self.referenceDate
            ),
            "In Progress"
        )

    def test_completed_jobs_from_customer_history(self):
        completedJob = self.createJob(
            jobID=101
        )

        upcomingJob = self.createJob(
            jobID=102,
            startDate="2026-12-20",
            completionDate="2026-12-23"
        )

        self.customer.addJob(completedJob)
        self.customer.addJob(upcomingJob)

        result = reports.getCompletedJobs(
            self.customer.jobList,
            self.referenceDate
        )

        self.assertEqual(
            result,
            [completedJob]
        )

    def test_upcoming_jobs_from_customer_history(self):
        completedJob = self.createJob(
            jobID=101
        )

        upcomingJob = self.createJob(
            jobID=102,
            startDate="2026-12-20",
            completionDate="2026-12-23"
        )

        self.customer.addJob(completedJob)
        self.customer.addJob(upcomingJob)

        result = reports.getUpcomingJobs(
            self.customer.jobList,
            self.referenceDate
        )

        self.assertEqual(
            result,
            [upcomingJob]
        )

    def test_in_progress_jobs_from_customer_history(self):
        completedJob = self.createJob(
            jobID=101
        )

        activeJob = self.createJob(
            jobID=102,
            startDate="2026-12-10",
            completionDate="2026-12-18"
        )

        self.customer.addJob(completedJob)
        self.customer.addJob(activeJob)

        result = reports.getInProgressJobs(
            self.customer.jobList,
            self.referenceDate
        )

        self.assertEqual(
            result,
            [activeJob]
        )

    def test_shared_job_reference(self):
        scheduledJobs = []

        job = self.createJob()

        self.customer.addJob(job)
        scheduledJobs.append(job)

        self.assertIs(
            scheduledJobs[0],
            self.customer.jobList[0]
        )

    def test_shared_job_changes_are_visible(self):
        scheduledJobs = []

        job = self.createJob()

        self.customer.addJob(job)
        scheduledJobs.append(job)

        scheduledJobs[0].project_name = (
            "Updated Painting Project"
        )

        self.assertEqual(
            self.customer.jobList[0].project_name,
            "Updated Painting Project"
        )


if __name__ == "__main__":
    unittest.main()
