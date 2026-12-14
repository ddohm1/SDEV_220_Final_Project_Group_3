
"""Optional demonstration data for ABC Painting Contractors."""

from datetime import date, timedelta
from decimal import Decimal


def loadDemoData(system, scheduledJobs, jobModule):
    """Populate empty application collections with sample records."""

    # Protect existing application data
    collections = (
        system.customerList,
        system.employeeList,
        system.materialList,
        system.estimateList,
        system.invoiceList,
        scheduledJobs
    )

    if any(collections):
        print("Demo data skipped: existing records found.")
        return False

    today = date.today()

    # Customers
    customers = [
        system.Customer(
            1000, "Sarah", "Johnson",
            "765-555-0101",
            "sarah@example.com",
            "123 Main Street"
        ),
        system.Customer(
            1001, "James", "Wilson",
            "765-555-0102",
            "james@example.com",
            "456 Oak Street"
        ),
        system.Customer(
            1002, "Emily", "Davis",
            "765-555-0103",
            "emily@example.com",
            "789 Maple Avenue"
        )
    ]

    # Employees
    employees = [
        system.Employee(
            1000, "John", "Smith",
            "765-555-0201",
            "Painter", Decimal("25.00")
        ),
        system.Employee(
            1001, "Mike", "Brown",
            "765-555-0202",
            "Painter", Decimal("30.00")
        ),
        system.Employee(
            1002, "David", "Miller",
            "765-555-0203",
            "Painter", Decimal("20.00")
        )
    ]

    # Material inventory
    materials = [
        system.Material(
            "Blue Paint", 100, Decimal("25.50")
        ),
        system.Material(
            "Brushes", 25, Decimal("8.00")
        ),
        system.Material(
            "Rollers", 5, Decimal("12.00")
        ),
        system.Material(
            "Primer", 15, Decimal("18.00")
        ),
        system.Material(
            "White Paint", 80, Decimal("22.00")
        ),
        system.Material(
            "Painter's Tape", 0, Decimal("5.00")
        )
    ]

    # Generate dates relative to the current day
    def jobDate(days):
        return (
            today + timedelta(days=days)
        ).isoformat()

    # Scheduled jobs
    customerByID = {
        customer.customerID: customer
        for customer in customers
    }

    employeeByName = {
        f"{employee.firstName} {employee.lastName}": employee
        for employee in employees
    }

    jobs = [
        system.PaintingJob(
            101,
            "Living Room Painting",
            [employeeByName["John Smith"]],
            jobDate(-9),
            jobDate(-5),
            1000
        ),

        system.PaintingJob(
            102,
            "Exterior House Painting",
            [employeeByName["Mike Brown"]],
            jobDate(-7),
            jobDate(-2),
            1001
        ),

        system.PaintingJob(
            103,
            "Bedroom Painting",
            [employeeByName["David Miller"]],
            jobDate(-1),
            jobDate(3),
            1002
        ),

        system.PaintingJob(
            104,
            "Kitchen Painting",
            [employeeByName["John Smith"]],
            jobDate(5),
            jobDate(8),
            1000
        ),

        system.PaintingJob(
            105,
            "Office Painting",
            [employeeByName["Mike Brown"]],
            jobDate(10),
            jobDate(14),
            1001
        )
    ]

    # Link scheduled jobs to customer history
    for job in jobs:
        customer = customerByID[job.customerID]
        customer.addJob(job)

    # Materials required for Sarah's estimate
    sarahMaterials = [
        system.Material(
            "Blue Paint", 10, Decimal("25.50")
        ),
        system.Material(
            "Brushes", 2, Decimal("8.00")
        )
    ]

    # Materials required for James's estimate
    jamesMaterials = [
        system.Material(
            "White Paint", 15, Decimal("22.00")
        ),
        system.Material(
            "Primer", 3, Decimal("18.00")
        ),
        system.Material(
            "Brushes", 2, Decimal("8.00")
        )
    ]

    # Materials required for Emily's estimate
    emilyMaterials = [
        system.Material(
            "Blue Paint", 7, Decimal("25.50")
        ),
        system.Material(
            "Primer", 3, Decimal("18.00")
        ),
        system.Material(
            "Brushes", 2, Decimal("8.00")
        ),
        system.Material(
            "Rollers", 1, Decimal("12.00")
        )
    ]

    # Customer estimates
    estimates = [
        system.Estimate(
            1000,
            1000,
            [employees[0], employees[1]],
            Decimal("8"),
            sarahMaterials,
            Decimal("7")
        ),
        system.Estimate(
            1001,
            1001,
            [employees[1]],
            Decimal("20"),
            jamesMaterials,
            Decimal("7")
        ),
        system.Estimate(
            1002,
            1002,
            [employees[2]],
            Decimal("10"),
            emilyMaterials,
            Decimal("7")
        )
    ]

    # Invoice information
    invoiceData = [
        (2000, 1000, "1500.00", "Paid"),
        (2001, 1001, "2000.00", "Unpaid"),
        (2002, 1002, "1000.00", "Partially Paid"),
        (2003, 1000, "800.00", "Paid"),
        (2004, 1001, "500.00", "Unpaid"),
        (2005, 1002, "700.00", "Partially Paid")
    ]

    invoices = []

    for invoiceID, customerID, subtotal, status in invoiceData:
        invoice = system.Invoice(
            invoiceID,
            customerID,
            Decimal(subtotal),
            Decimal("7")
        )

        invoice.paymentStatus = status
        invoices.append(invoice)

    # Populate existing application collections
    system.customerList.extend(customers)
    system.employeeList.extend(employees)
    system.materialList.extend(materials)
    system.estimateList.extend(estimates)
    system.invoiceList.extend(invoices)
    scheduledJobs.extend(jobs)

    # Update ID counters to prevent duplicate IDs
    system.customerCount = 1003
    system.employeeCount = 1003
    system.estimateCount = 1003

    print("Demo data loaded successfully.")
    print(f"Customers: {len(customers)}")
    print(f"Employees: {len(employees)}")
    print(f"Materials: {len(materials)}")
    print(f"Scheduled jobs: {len(jobs)}")
    print(f"Estimates: {len(estimates)}")
    print(f"Invoices: {len(invoices)}")

    return True
