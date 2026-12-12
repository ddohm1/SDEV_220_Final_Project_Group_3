from dbm import error
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import abc_painting_contractors_system as system
import reports
import sys
import demo_data
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import math
import importlib.util
import io

from pathlib import Path
from contextlib import redirect_stdout
from datetime import date


# Load Job Scheduling and Materials Tracking module
jobModulePath = Path(__file__).resolve().parent / (
    "#Implement Job Scheduling.py"
)

jobModuleSpec = importlib.util.spec_from_file_location(
    "job_scheduling",
    jobModulePath
)

jobModule = importlib.util.module_from_spec(
    jobModuleSpec
)

# Suppress demonstration output during import
with redirect_stdout(io.StringIO()):
    jobModuleSpec.loader.exec_module(jobModule)


# GUI collections
scheduledJobs = []
trackedMaterials = system.materialList


# Employees assigned to the current estimate
estimateEmployees = []

# Estimates created through the GUI
createdEstimates = system.estimateList

# Main application window
root = tk.Tk()
root.title("ABC Painting Contractors System")
root.geometry("1100x700")
root.minsize(900, 600)
root.configure(bg="#F4F6F9")


# Header
header = tk.Frame(root, bg="#20364E", height=90)
header.pack(fill="x")
header.pack_propagate(False)

tk.Label(
    header,
    text="ABC Painting Contractors",
    font=("Arial", 24, "bold"),
    bg="#20364E",
    fg="white"
).pack(pady=(15, 0))

tk.Label(
    header,
    text="Business Management System",
    font=("Arial", 12),
    bg="#20364E",
    fg="white"
).pack()


# Main container
mainFrame = tk.Frame(root, bg="#F4F6F9")
mainFrame.pack(fill="both", expand=True)


# Sidebar
sidebar = tk.Frame(
    mainFrame,
    bg="#293F56",
    width=230
)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)



# Responsive content area
contentContainer = tk.Frame(
    mainFrame,
    bg="#F4F6F9"
)
contentContainer.pack(
    side="right",
    fill="both",
    expand=True
)

# Scrollable canvas
contentCanvas = tk.Canvas(
    contentContainer,
    bg="#F4F6F9",
    highlightthickness=0
)

verticalScrollbar = ttk.Scrollbar(
    contentContainer,
    orient="vertical",
    command=contentCanvas.yview
)

verticalScrollbar.pack(
    side="right",
    fill="y"
)

horizontalScrollbar = ttk.Scrollbar(
    contentContainer,
    orient="horizontal",
    command=contentCanvas.xview
)

horizontalScrollbar.pack(
    side="bottom",
    fill="x"
)

contentCanvas.configure(
    xscrollcommand=horizontalScrollbar.set
)

contentCanvas.pack(
    side="left",
    fill="both",
    expand=True
)

contentCanvas.configure(
    yscrollcommand=verticalScrollbar.set
)

# Main page content
contentFrame = tk.Frame(
    contentCanvas,
    bg="#F4F6F9"
)

contentWindow = contentCanvas.create_window(
    (0, 0),
    window=contentFrame,
    anchor="nw"
)


# Automatically adjust content dimensions
resizeJob = None


def updateContentSize(event=None):
    global resizeJob

    if resizeJob is None:
        resizeJob = contentCanvas.after_idle(
            applyContentSize
        )


def applyContentSize():
    global resizeJob
    resizeJob = None

    canvasWidth = contentCanvas.winfo_width()
    canvasHeight = contentCanvas.winfo_height()

    requiredWidth = contentFrame.winfo_reqwidth()
    requiredHeight = contentFrame.winfo_reqheight()

    contentWidth = max(
        canvasWidth,
        requiredWidth
    )

    contentHeight = max(
        canvasHeight,
        requiredHeight
    )

    contentCanvas.itemconfigure(
        contentWindow,
        width=contentWidth,
        height=contentHeight
    )

    contentCanvas.configure(
        scrollregion=(
            0,
            0,
            contentWidth,
            contentHeight
        )
    )


contentFrame.bind(
    "<Configure>",
    updateContentSize
)

contentCanvas.bind(
    "<Configure>",
    updateContentSize
)


# Mouse wheel scrolling
def scrollContent(event):
    widget = root.winfo_containing(
        event.x_root,
        event.y_root
    )

    if widget is None or event.delta == 0:
        return

    # Check whether the pointer is inside the content area
    currentWidget = widget

    while currentWidget is not None:
        if currentWidget == contentContainer:
            break

        currentWidget = getattr(
            currentWidget,
            "master",
            None
        )

    if currentWidget is None:
        return

    direction = -1 if event.delta > 0 else 1
    steps = max(1, abs(int(event.delta / 120)))

    # Scroll tables and text areas when possible
    if isinstance(widget, (ttk.Treeview, tk.Text)):
        first, last = widget.yview()

        canScrollUp = direction < 0 and first > 0
        canScrollDown = direction > 0 and last < 1

        if canScrollUp or canScrollDown:
            widget.yview_scroll(
                direction * steps,
                "units"
            )
            return "break"

    # Otherwise, scroll the main page
    contentCanvas.yview_scroll(
        direction * steps,
        "units"
    )

    return "break"


# Process scrolling before standard widget bindings
def configureMouseWheel(widget):
    tags = widget.bindtags()

    if "ContentMouseWheel" not in tags:
        widget.bindtags(
            ("ContentMouseWheel",) + tags
        )

    for child in widget.winfo_children():
        configureMouseWheel(child)


root.bind_class(
    "ContentMouseWheel",
    "<MouseWheel>",
    scrollContent
)

# Reset scrolling after page navigation
def resetContentScroll():
    contentFrame.update_idletasks()
    updateContentSize()

    configureMouseWheel(contentContainer)

    contentCanvas.yview_moveto(0)
    contentCanvas.xview_moveto(0)


# Clear current page
def clearContent():
    for widget in contentFrame.winfo_children():
        widget.destroy()

    contentCanvas.yview_moveto(0)
    contentCanvas.xview_moveto(0)

    contentCanvas.after_idle(
        resetContentScroll
    )



# Dashboard
def showDashboard():
    clearContent()

    tk.Label(
        contentFrame,
        text="Dashboard",
        font=("Arial", 24, "bold"),
        bg="#F4F6F9",
        fg="#20364E"
    ).pack(pady=(25, 10))

    tk.Label(
        contentFrame,
        text="Welcome to ABC Painting Contractors",
        font=("Arial", 14),
        bg="#F4F6F9",
        fg="#526477"
    ).pack(pady=(0, 20))

    # Calculate dashboard statistics
    totalCustomers = len(system.customerList)
    totalInvoices = len(system.invoiceList)

    paidInvoices = sum(
        1 for invoice in system.invoiceList
        if invoice.paymentStatus == "Paid"
    )

    unpaidInvoices = sum(
        1 for invoice in system.invoiceList
        if invoice.paymentStatus == "Unpaid"
    )

    partiallyPaid = sum(
        1 for invoice in system.invoiceList
        if invoice.paymentStatus == "Partially Paid"
    )

    totalInvoiced = sum(
        invoice.total for invoice in system.invoiceList
    )

    # Job Scheduling statistics
    totalJobs = len(scheduledJobs)

    # Materials Tracking statistics
    totalMaterials = len(trackedMaterials)

    lowStockMaterials = sum(
        1 for material in trackedMaterials
        if 0 < material.quantity <= 10
    )

    outOfStockMaterials = sum(
        1 for material in trackedMaterials
        if material.quantity == 0
    )

    # Employee statistics
    totalEmployees = len(system.employeeList)

    # Estimate statistics
    totalEstimates = len(createdEstimates)

    totalEstimatedValue = sum(
        (
            Decimal(str(estimate.totalCost))
            for estimate in createdEstimates
        ),
        Decimal("0.00")
    )

    # Inventory value statistics
    totalInventoryValue = sum(
        (
            Decimal(str(material.cost)) *
            Decimal(str(material.quantity))
            for material in trackedMaterials
        ),
        Decimal("0.00")
    )

    # Statistics container
    statsFrame = tk.Frame(
        contentFrame,
        bg="#F4F6F9"
    )
    statsFrame.pack(
        fill="x",
        padx=30,
        pady=15
    )

    for column in range(2):
        statsFrame.columnconfigure(column, weight=1)

    # Create statistic cards
    def createCard(title, value, color, row, column):
        card = tk.Frame(
            statsFrame,
            bg="white",
            highlightbackground="#DCE2E8",
            highlightthickness=1
        )

        card.grid(
            row=row,
            column=column,
            padx=10,
            pady=10,
            sticky="nsew"
        )

        tk.Frame(
            card,
            bg=color,
            height=5
        ).pack(fill="x")

        tk.Label(
            card,
            text=title,
            font=("Arial", 12),
            bg="white",
            fg="#526477"
        ).pack(pady=(15, 5))

        tk.Label(
            card,
            text=value,
            font=("Arial", 25, "bold"),
            bg="white",
            fg=color
        ).pack(pady=(0, 20))

    createCard(
        "Total Customers",
        totalCustomers,
        "#20364E",
        0, 0
    )

    createCard(
        "Total Invoices",
        totalInvoices,
        "#20364E",
        0, 1
    )

    createCard(
        "Paid Invoices",
        paidInvoices,
        "#27845B",
        1, 0
    )

    createCard(
        "Unpaid Invoices",
        unpaidInvoices,
        "#A94442",
        1, 1
    )

    createCard(
        "Partially Paid",
        partiallyPaid,
        "#B7791F",
        2, 0
    )

    createCard(
        "Total Invoiced",
        f"${totalInvoiced:,.2f}",
        "#20364E",
        2, 1
    )

    createCard(
        "Scheduled Projects",
        totalJobs,
        "#20364E",
        3, 0
    )

    createCard(
        "Material Types",
        totalMaterials,
        "#20364E",
        3, 1
    )

    createCard(
        "Low Stock Materials",
        lowStockMaterials,
        "#B7791F",
        4, 0
    )

    createCard(
        "Out of Stock Materials",
        outOfStockMaterials,
        "#A94442",
        4, 1
    )

    createCard(
        "Total Employees",
        totalEmployees,
        "#376DA3",
        5, 0
    )

    createCard(
        "Total Estimates",
        totalEstimates,
        "#376DA3",
        5, 1
    )

    createCard(
        "Total Estimated Value",
        f"${totalEstimatedValue:,.2f}",
        "#27845B",
        6, 0
    )

    createCard(
        "Total Inventory Value",
        f"${totalInventoryValue:,.2f}",
        "#27845B",
        6, 1
    )

    # Quick actions
    actionFrame = tk.Frame(
        contentFrame,
        bg="#F4F6F9"
    )

    actionFrame.pack(
        fill="x",
        padx=40,
        pady=15
    )

    for column in range(2):
        actionFrame.columnconfigure(
            column,
            weight=1
        )

    ttk.Button(
        actionFrame,
        text="Add Customer",
        command=showCustomers
    ).grid(
        row=0,
        column=0,
        sticky="ew",
        padx=10,
        pady=5
    )

    ttk.Button(
        actionFrame,
        text="Generate Invoice",
        command=showInvoices
    ).grid(
        row=0,
        column=1,
        sticky="ew",
        padx=10,
        pady=5
    )

    ttk.Button(
        actionFrame,
        text="Schedule Project",
        command=showJobs
    ).grid(
        row=1,
        column=0,
        sticky="ew",
        padx=10,
        pady=5
    )

    ttk.Button(
        actionFrame,
        text="Manage Materials",
        command=showMaterials
    ).grid(
        row=1,
        column=1,
        sticky="ew",
        padx=10,
        pady=5
    )

    ttk.Button(
        actionFrame,
        text="Create Estimate",
        command=showEstimates
    ).grid(
        row=2,
        column=0,
        columnspan=2,
        sticky="ew",
        padx=10,
        pady=5
    )
    
    updateContentSize()


# Customer Management page
def showCustomers():
    clearContent()

    tk.Label(
        contentFrame,
        text="Customer Management",
        font=("Arial", 22, "bold"),
        bg="#F4F6F9",
        fg="#20364E"
    ).pack(pady=20)

    selectedCustomer = None

    # Customer form
    formFrame = ttk.LabelFrame(
        contentFrame,
        text="Add / Update Customer",
        padding=15
    )
    formFrame.pack(fill="x", padx=20, pady=10)
    formFrame.columnconfigure(1, weight=1)

    fields = [
        "First Name",
        "Last Name",
        "Phone Number",
        "Email",
        "Address"
    ]

    entries = {}

    for index, field in enumerate(fields):
        ttk.Label(
            formFrame,
            text=field
        ).grid(
            row=index,
            column=0,
            padx=10,
            pady=5,
            sticky="w"
        )

        entry = ttk.Entry(formFrame, width=40)

        entry.grid(
            row=index,
            column=1,
            padx=10,
            pady=5,
            sticky="ew"
        )

        entries[field] = entry

    selectedLabel = ttk.Label(
        formFrame,
        text="No customer selected"
    )

    selectedLabel.grid(
        row=5,
        column=0,
        columnspan=2,
        pady=5
    )

    # Validate customer information
    def getFormData():
        data = {
            field: entries[field].get().strip()
            for field in fields
        }

        if not all(data.values()):
            raise ValueError(
                "Please complete all fields."
            )

        phone = data["Phone Number"]

        allowedCharacters = "0123456789()+- ."

        if (
            any(
                character not in allowedCharacters
                for character in phone
            )
            or not any(
                character.isdigit()
                for character in phone
            )
        ):
            raise ValueError(
                "Please enter a valid phone number."
            )

        email = data["Email"]
        emailParts = email.split("@")

        if (
            len(emailParts) != 2
            or not emailParts[0]
            or "." not in emailParts[1]
            or emailParts[1].startswith(".")
            or emailParts[1].endswith(".")
            or any(c.isspace() for c in email)
        ):
            raise ValueError(
                "Please enter a valid email address."
            )

        return data

    # Clear customer form
    def clearForm():
        nonlocal selectedCustomer

        selectedCustomer = None

        for entry in entries.values():
            entry.delete(0, tk.END)

        selectedLabel.config(
            text="No customer selected"
        )

        updateButton.config(state="disabled")
        addButton.config(state="normal")

        for item in customerTable.selection():
            customerTable.selection_remove(item)

    # Add new customer
    def saveCustomer():
        try:
            data = getFormData()

            customer = system.Customer(
                system.customerCount,
                data["First Name"],
                data["Last Name"],
                data["Phone Number"],
                data["Email"],
                data["Address"]
            )

            system.customerList.append(customer)
            system.customerCount += 1

            refreshTable()
            clearForm()

            messagebox.showinfo(
                "Success",
                "Customer added successfully."
            )

        except ValueError as error:
            messagebox.showerror(
                "Error",
                str(error)
            )

    # Update selected customer
    def updateCustomer():
        if selectedCustomer is None:
            messagebox.showwarning(
                "Warning",
                "Please select a customer first."
            )
            return

        try:
            data = getFormData()

            selectedCustomer.firstName = data["First Name"]
            selectedCustomer.lastName = data["Last Name"]
            selectedCustomer.phoneNum = data["Phone Number"]
            selectedCustomer.email = data["Email"]
            selectedCustomer.address = data["Address"]

            refreshTable()
            clearForm()

            messagebox.showinfo(
                "Success",
                "Customer updated successfully."
            )

        except ValueError as error:
            messagebox.showerror(
                "Error",
                str(error)
            )

    # Customer action buttons
    buttonFrame = ttk.Frame(formFrame)

    buttonFrame.grid(
        row=6,
        column=0,
        columnspan=2,
        pady=10
    )

    addButton = ttk.Button(
        buttonFrame,
        text="Add Customer",
        command=saveCustomer
    )
    addButton.pack(side="left", padx=5)

    updateButton = ttk.Button(
        buttonFrame,
        text="Update Customer",
        command=updateCustomer,
        state="disabled"
    )
    updateButton.pack(side="left", padx=5)

    ttk.Button(
        buttonFrame,
        text="Clear Form",
        command=clearForm
    ).pack(side="left", padx=5)

    # Customer search
    searchFrame = ttk.LabelFrame(
        contentFrame,
        text="Search Customer",
        padding=10
    )

    searchFrame.pack(
        fill="x",
        padx=20,
        pady=10
    )

    searchFrame.columnconfigure(1, weight=1)

    ttk.Label(
        searchFrame,
        text="First Name:"
    ).grid(
        row=0,
        column=0,
        padx=5,
        pady=5,
        sticky="w"
    )

    searchFirstName = ttk.Entry(searchFrame)

    searchFirstName.grid(
        row=0,
        column=1,
        padx=5,
        pady=5,
        sticky="ew"
    )

    ttk.Label(
        searchFrame,
        text="Last Name:"
    ).grid(
        row=1,
        column=0,
        padx=5,
        pady=5,
        sticky="w"
    )

    searchLastName = ttk.Entry(searchFrame)

    searchLastName.grid(
        row=1,
        column=1,
        padx=5,
        pady=5,
        sticky="ew"
    )

    # Search using the existing system function
    def searchCustomer():
        firstName = searchFirstName.get().strip()
        lastName = searchLastName.get().strip()

        if not firstName or not lastName:
            messagebox.showwarning(
                "Warning",
                "Please enter both first and last names."
            )
            return

        customer = system.searchForCustomer(
            firstName,
            lastName,
            system.customerList
        )

        clearForm()

        if customer.customerID == 0:
            refreshTable([])

            messagebox.showinfo(
                "Search Result",
                "Customer not found."
            )
            return

        # Include all customers with matching names
        matches = [
            item for item in system.customerList
            if item.firstName.lower() == firstName.lower()
            and item.lastName.lower() == lastName.lower()
        ]

        refreshTable(matches)

    # Reset search results
    def clearSearch():
        searchFirstName.delete(0, tk.END)
        searchLastName.delete(0, tk.END)

        clearForm()
        refreshTable()

    searchButtonFrame = ttk.Frame(searchFrame)

    searchButtonFrame.grid(
        row=2,
        column=0,
        columnspan=2,
        pady=5
    )

    ttk.Button(
        searchButtonFrame,
        text="Search",
        command=searchCustomer
    ).pack(side="left", padx=5)

    ttk.Button(
        searchButtonFrame,
        text="Show All Customers",
        command=clearSearch
    ).pack(side="left", padx=5)

    # Customer table
    tableFrame = ttk.LabelFrame(
        contentFrame,
        text="Customer List",
        padding=10
    )

    tableFrame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=15
    )

    tableFrame.columnconfigure(0, weight=1)
    tableFrame.rowconfigure(0, weight=1)

    columns = (
        "ID",
        "First Name",
        "Last Name",
        "Phone",
        "Email",
        "Address"
    )

    customerTable = ttk.Treeview(
        tableFrame,
        columns=columns,
        show="headings",
        selectmode="browse",
        height=10
    )

    for column in columns:
        customerTable.heading(
            column,
            text=column
        )

        customerTable.column(
            column,
            width=110
        )

    customerTable.column("ID", width=60)
    customerTable.column("Phone", width=130)
    customerTable.column("Email", width=180)
    customerTable.column("Address", width=200)

    verticalScrollbar = ttk.Scrollbar(
        tableFrame,
        orient="vertical",
        command=customerTable.yview
    )

    horizontalScrollbar = ttk.Scrollbar(
        tableFrame,
        orient="horizontal",
        command=customerTable.xview
    )

    customerTable.configure(
        yscrollcommand=verticalScrollbar.set,
        xscrollcommand=horizontalScrollbar.set
    )

    customerTable.grid(
        row=0,
        column=0,
        sticky="nsew"
    )

    verticalScrollbar.grid(
        row=0,
        column=1,
        sticky="ns"
    )

    horizontalScrollbar.grid(
        row=1,
        column=0,
        sticky="ew"
    )

    countLabel = ttk.Label(
        tableFrame,
        text=""
    )

    countLabel.grid(
        row=2,
        column=0,
        sticky="w",
        pady=5
    )

    # Refresh customer records
    def refreshTable(customers=None):
        if customers is None:
            customers = system.customerList

        for item in customerTable.get_children():
            customerTable.delete(item)

        for customer in customers:
            customerTable.insert(
                "",
                "end",
                iid=str(customer.customerID),
                values=(
                    customer.customerID,
                    customer.firstName,
                    customer.lastName,
                    customer.phoneNum,
                    customer.email,
                    customer.address
                )
            )

        countLabel.config(
            text=(
                f"Showing {len(customers)} of "
                f"{len(system.customerList)} customers"
            )
        )

    # Load selected customer into the form
    def selectCustomer(event=None):
        nonlocal selectedCustomer

        selection = customerTable.selection()

        if not selection:
            return

        customerID = int(selection[0])

        selectedCustomer = next(
            (
                customer
                for customer in system.customerList
                if customer.customerID == customerID
            ),
            None
        )

        if selectedCustomer is None:
            return

        values = {
            "First Name": selectedCustomer.firstName,
            "Last Name": selectedCustomer.lastName,
            "Phone Number": selectedCustomer.phoneNum,
            "Email": selectedCustomer.email,
            "Address": selectedCustomer.address
        }

        for field, value in values.items():
            entries[field].delete(0, tk.END)
            entries[field].insert(0, str(value))

        selectedLabel.config(
            text=(
                f"Editing Customer ID: "
                f"{selectedCustomer.customerID}"
            )
        )

        updateButton.config(state="normal")
        addButton.config(state="disabled")

    customerTable.bind(
        "<<TreeviewSelect>>",
        selectCustomer
    )

    refreshTable()
    updateContentSize()



# Invoice Generation page
def showInvoices():
    clearContent()

    tk.Label(
        contentFrame,
        text="Invoice Generation",
        font=("Arial", 22, "bold"),
        bg="#F4F6F9",
        fg="#20364E"
    ).pack(pady=20)

    formFrame = ttk.LabelFrame(
        contentFrame,
        text="Generate Customer Invoice",
        padding=15
    )
    formFrame.pack(fill="x", padx=20, pady=10)

    # Customer selection
    ttk.Label(
        formFrame,
        text="Customer:"
    ).grid(row=0, column=0, padx=10, pady=5, sticky="w")

    customerOptions = [
        f"{c.customerID} - {c.firstName} {c.lastName}"
        for c in system.customerList
    ]

    customerBox = ttk.Combobox(
        formFrame,
        values=customerOptions,
        state="readonly",
        width=35
    )
    customerBox.grid(row=0, column=1, padx=10, pady=5)

    if customerOptions:
        customerBox.current(0)

    # Project cost
    ttk.Label(
        formFrame,
        text="Project Cost ($):"
    ).grid(row=1, column=0, padx=10, pady=5, sticky="w")

    costEntry = ttk.Entry(formFrame, width=38)
    costEntry.grid(row=1, column=1, padx=10, pady=5)

    # Sales tax rate
    ttk.Label(
        formFrame,
        text="Sales Tax Rate (%):"
    ).grid(row=2, column=0, padx=10, pady=5, sticky="w")

    taxEntry = ttk.Entry(formFrame, width=38)
    taxEntry.grid(row=2, column=1, padx=10, pady=5)
    taxEntry.insert(0, "7")

    # Calculation results
    taxResult = tk.StringVar(value="Sales Tax: $0.00")
    totalResult = tk.StringVar(value="Total: $0.00")

    ttk.Label(
        formFrame,
        textvariable=taxResult
    ).grid(row=3, column=1, pady=5)

    ttk.Label(
        formFrame,
        textvariable=totalResult,
        font=("Arial", 12, "bold")
    ).grid(row=4, column=1, pady=5)

    # Calculate sales tax
    def calculateTax():
        try:
            subtotal = Decimal(costEntry.get())
            taxRate = Decimal(taxEntry.get())

            system.calculateSalesTax(subtotal, taxRate)

            subtotal = subtotal.quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            )

            salesTax = system.calculateSalesTax(
                subtotal,
                taxRate
            )

            total = subtotal + salesTax

            taxResult.set(f"Sales Tax: ${salesTax:.2f}")
            totalResult.set(f"Total: ${total:.2f}")

        except (ValueError, InvalidOperation) as error:
            messagebox.showerror("Error", str(error))

    # Generate customer invoice
    def createInvoice():
        try:
            if not customerBox.get():
                raise ValueError("Please select a customer.")

            customerID = int(
                customerBox.get().split(" - ")[0]
            )

            subtotal = Decimal(costEntry.get())
            taxRate = Decimal(taxEntry.get())

            invoice = system.generateCustomerInvoice(
                customerID,
                subtotal,
                taxRate
            )

            messagebox.showinfo(
                "Invoice Created",
                system.displayInvoice(invoice)
            )

            clearFilters()

            costEntry.delete(0, tk.END)

            taxResult.set("Sales Tax: $0.00")
            totalResult.set("Total: $0.00")

        except (ValueError, InvalidOperation) as error:
            messagebox.showerror("Error", str(error))

    # Invoice buttons
    buttonFrame = ttk.Frame(formFrame)
    buttonFrame.grid(row=5, column=0, columnspan=2, pady=10)

    ttk.Button(
        buttonFrame,
        text="Calculate Sales Tax",
        command=calculateTax
    ).pack(side="left", padx=5)

    ttk.Button(
        buttonFrame,
        text="Generate Invoice",
        command=createInvoice
    ).pack(side="left", padx=5)

    # Invoice table
    tableFrame = ttk.LabelFrame(
        contentFrame,
        text="Invoice List",
        padding=10
    )
    tableFrame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )

    # Invoice search and filter controls
    filterFrame = ttk.Frame(tableFrame)
    filterFrame.pack(fill="x", pady=(0, 10))

    ttk.Label(
        filterFrame,
        text="Search:"
    ).pack(side="left", padx=5)

    searchVar = tk.StringVar()

    searchEntry = ttk.Entry(
        filterFrame,
        textvariable=searchVar,
        width=22
    )
    searchEntry.pack(side="left", padx=5)

    ttk.Label(
        filterFrame,
        text="Filter Status:"
    ).pack(side="left", padx=5)

    filterVar = tk.StringVar(value="All Statuses")

    filterBox = ttk.Combobox(
        filterFrame,
        textvariable=filterVar,
        values=(
            "All Statuses",
            "Unpaid",
            "Paid",
            "Partially Paid"
        ),
        state="readonly",
        width=15
    )
    filterBox.pack(side="left", padx=5)

    invoiceCount = tk.StringVar(value="")


    columns = (
        "Invoice ID",
        "Customer ID",
        "Subtotal",
        "Sales Tax",
        "Total",
        "Status"
    )

    invoiceTableContainer = ttk.Frame(tableFrame)

    invoiceTable = ttk.Treeview(
        invoiceTableContainer,
        columns=columns,
        show="headings",
        height=10
    )

    for column in columns:
        invoiceTable.heading(column, text=column)
        invoiceTable.column(column, width=100)

    

    # Payment status colors
    invoiceTable.tag_configure(
        "Paid",
        background="#E4F4E8",
        foreground="#216E39"
    )

    invoiceTable.tag_configure(
        "Unpaid",
        background="#FCE8E8",
        foreground="#A94442"
    )

    invoiceTable.tag_configure(
        "Partially Paid",
        background="#FFF4D6",
        foreground="#946200"
    )

    # Refresh, search and filter invoices
    def refreshInvoiceTable(*args):
        for item in invoiceTable.get_children():
            invoiceTable.delete(item)

        searchText = searchVar.get().strip().lower()
        selectedStatus = filterVar.get()

        visibleCount = 0

        for invoice in system.invoiceList:

            customer = next(
                (
                    c for c in system.customerList
                    if c.customerID == invoice.customerID
                ),
                None
            )

            customerName = ""

            if customer is not None:
                customerName = (
                    f"{customer.firstName} "
                    f"{customer.lastName}"
                )

            searchData = (
                f"{invoice.invoiceID} "
                f"{invoice.customerID} "
                f"{customerName}"
            ).lower()

            # Search filter
            if searchText not in searchData:
                continue

            # Payment status filter
            if (
                selectedStatus != "All Statuses"
                and invoice.paymentStatus != selectedStatus
            ):
                continue

            invoiceTable.insert(
                "",
                "end",
                values=(
                    invoice.invoiceID,
                    invoice.customerID,
                    f"${invoice.subtotal:.2f}",
                    f"${invoice.salesTax:.2f}",
                    f"${invoice.total:.2f}",
                    invoice.paymentStatus
                ),
                tags=(invoice.paymentStatus,)
            )

            visibleCount += 1

        invoiceCount.set(
            f"Showing {visibleCount} of "
            f"{len(system.invoiceList)} invoices"
        )

    # Clear search and filters
    def clearFilters():
        searchVar.set("")
        filterVar.set("All Statuses")
        refreshInvoiceTable()

    ttk.Button(
        filterFrame,
        text="Clear",
        command=clearFilters
    ).pack(side="left", padx=5)

    ttk.Label(
        tableFrame,
        textvariable=invoiceCount
    ).pack(
        side="bottom",
        anchor="w",
        pady=5
    )

    # Automatically refresh when filters change
    searchVar.trace_add("write", refreshInvoiceTable)
    filterVar.trace_add("write", refreshInvoiceTable)

    refreshInvoiceTable()



    # Payment status controls
    paymentFrame = ttk.Frame(tableFrame)
    paymentFrame.pack(
        side="bottom",
        fill="x",
        pady=10
    )


    # Invoice table container
    invoiceTableContainer.pack(
        side="top",
        fill="both",
        expand=True
    )

    # Vertical scrollbar
    invoiceVerticalScrollbar = ttk.Scrollbar(
        invoiceTableContainer,
        orient="vertical",
        command=invoiceTable.yview
    )

    # Horizontal scrollbar
    invoiceHorizontalScrollbar = ttk.Scrollbar(
        invoiceTableContainer,
        orient="horizontal",
        command=invoiceTable.xview
    )

    invoiceTable.configure(
        yscrollcommand=invoiceVerticalScrollbar.set,
        xscrollcommand=invoiceHorizontalScrollbar.set
    )

    invoiceTable.grid(
        row=0,
        column=0,
        sticky="nsew"
    )

    invoiceVerticalScrollbar.grid(
        row=0,
        column=1,
        sticky="ns"
    )

    invoiceHorizontalScrollbar.grid(
        row=1,
        column=0,
        sticky="ew"
    )

    invoiceTableContainer.rowconfigure(0, weight=1)
    invoiceTableContainer.columnconfigure(0, weight=1)


    ttk.Label(
        paymentFrame,
        text="Payment Status:"
    ).pack(side="left", padx=5)

    statusBox = ttk.Combobox(
        paymentFrame,
        values=("Unpaid", "Paid", "Partially Paid"),
        state="readonly",
        width=15
    )
    statusBox.pack(side="left", padx=5)
    statusBox.current(0)

    # Update payment status
    def updateStatus():
        selected = invoiceTable.selection()

        if not selected:
            messagebox.showerror(
                "Error",
                "Please select an invoice."
            )
            return

        try:
            invoiceID = int(
                invoiceTable.item(selected[0])["values"][0]
            )

            system.recordPaymentStatus(
                invoiceID,
                statusBox.get()
            )

            messagebox.showinfo(
                "Success",
                "Payment status updated."
            )

            refreshInvoiceTable()

        except ValueError as error:
            messagebox.showerror("Error", str(error))

    ttk.Button(
        paymentFrame,
        text="Update Status",
        command=updateStatus
    ).pack(side="left", padx=5)

    # View selected invoice
    def viewInvoice():
        selected = invoiceTable.selection()

        if not selected:
            messagebox.showerror(
                "Error",
                "Please select an invoice."
            )
            return

        invoiceID = int(
            invoiceTable.item(selected[0])["values"][0]
        )

        for invoice in system.invoiceList:
            if invoice.invoiceID == invoiceID:
                messagebox.showinfo(
                    "Customer Invoice",
                    system.displayInvoice(invoice)
                )
                return

    ttk.Button(
        paymentFrame,
        text="View Invoice",
        command=viewInvoice
    ).pack(side="left", padx=5)


    # Save selected invoice to a text file
    def saveInvoice():
        selected = invoiceTable.selection()

        if not selected:
            messagebox.showwarning(
                "Selection Required",
                "Please select an invoice."
            )
            return

        invoiceID = int(
            invoiceTable.item(selected[0])["values"][0]
        )

        invoice = next(
            (
                item for item in system.invoiceList
                if item.invoiceID == invoiceID
            ),
            None
        )

        if invoice is None:
            messagebox.showerror(
                "Error",
                "Invoice not found."
            )
            return

        filePath = filedialog.asksaveasfilename(
            parent=root,
            title="Save Customer Invoice",
            defaultextension=".txt",
            initialfile=f"Invoice_{invoiceID}.txt",
            filetypes=[
                ("Text Files", "*.txt"),
                ("All Files", "*.*")
            ]
        )

        if not filePath:
            return

        try:
            invoiceText = system.displayInvoice(invoice)

            with open(
                filePath,
                "w",
                encoding="utf-8"
            ) as file:
                file.write(invoiceText)

            messagebox.showinfo(
                "Success",
                "Invoice saved successfully."
            )

        except (OSError, TypeError) as error:
            messagebox.showerror(
                "Save Error",
                str(error)
            )

    ttk.Button(
        paymentFrame,
        text="Save Invoice",
        command=saveInvoice
    ).pack(side="left", padx=5)




# Estimate Management page
def showEstimates():
    clearContent()

    tk.Label(
        contentFrame,
        text="Estimate Management",
        font=("Arial", 24, "bold"),
        bg="#F4F6F9",
        fg="#20364E"
    ).pack(pady=(20, 10))

    # Materials required for the current estimate
    selectedMaterials = []

    # Customer selection
    customerFrame = ttk.LabelFrame(
        contentFrame,
        text="Customer Selection",
        padding=10
    )
    customerFrame.pack(fill="x", padx=25, pady=5)

    customers = {
        f"{c.customerID} - {c.firstName} {c.lastName}": c
        for c in system.customerList
    }

    ttk.Label(
        customerFrame,
        text="Customer:"
    ).pack(side="left", padx=5)

    customerBox = ttk.Combobox(
        customerFrame,
        values=list(customers),
        state="readonly"
    )
    customerBox.pack(
        side="left", fill="x",
        expand=True, padx=5
    )

    # Employee registration
    employeeFrame = ttk.LabelFrame(
        contentFrame,
        text="Employee Registration",
        padding=10
    )
    employeeFrame.pack(fill="x", padx=25, pady=5)

    fields = [
        "First Name",
        "Last Name",
        "Phone Number",
        "Position",
        "Hourly Pay Rate ($)"
    ]

    entries = {}

    for index, field in enumerate(fields):
        row = index // 2
        column = (index % 2) * 2

        ttk.Label(
            employeeFrame,
            text=field
        ).grid(
            row=row, column=column,
            padx=5, pady=5, sticky="w"
        )

        entry = ttk.Entry(employeeFrame, width=20)
        entry.grid(
            row=row, column=column + 1,
            padx=5, pady=5, sticky="ew"
        )

        entries[field] = entry

    employeeFrame.columnconfigure(1, weight=1)
    employeeFrame.columnconfigure(3, weight=1)

    # Employee selection
    assignedFrame = ttk.LabelFrame(
        contentFrame,
        text="Assigned Employees",
        padding=10
    )
    assignedFrame.pack(fill="x", padx=25, pady=5)

    employeeBox = ttk.Combobox(
        assignedFrame,
        state="readonly"
    )
    employeeBox.pack(fill="x", pady=5)

    employeeTableContainer = ttk.Frame(assignedFrame)

    employeeTable = ttk.Treeview(
        employeeTableContainer,
        columns=("ID", "Name", "Position", "Rate"),
        show="headings",
        height=5,
        selectmode="browse"
    )

    for column in ("ID", "Name", "Position", "Rate"):
        employeeTable.heading(column, text=column)
        employeeTable.column(
            column, width=120, anchor="center"
        )


    employeeTableContainer.pack(fill="x", pady=5)

    employeeVerticalScrollbar = ttk.Scrollbar(
        employeeTableContainer,
        orient="vertical",
        command=employeeTable.yview
    )

    employeeHorizontalScrollbar = ttk.Scrollbar(
        employeeTableContainer,
        orient="horizontal",
        command=employeeTable.xview
    )

    employeeTable.configure(
        yscrollcommand=employeeVerticalScrollbar.set,
        xscrollcommand=employeeHorizontalScrollbar.set
    )

    employeeTable.grid(
        row=0, column=0, sticky="nsew"
    )

    employeeVerticalScrollbar.grid(
        row=0, column=1, sticky="ns"
    )

    employeeHorizontalScrollbar.grid(
        row=1, column=0, sticky="ew"
    )

    employeeTableContainer.rowconfigure(0, weight=1)
    employeeTableContainer.columnconfigure(0, weight=1)

    # Material selection
    materialFrame = ttk.LabelFrame(
        contentFrame,
        text="Required Materials",
        padding=10
    )
    materialFrame.pack(fill="x", padx=25, pady=5)

    materials = {
        f"{m.name} - ${m.cost:.2f} "
        f"({m.quantity} available)": m
        for m in trackedMaterials
    }

    ttk.Label(
        materialFrame,
        text="Material:"
    ).grid(row=0, column=0, padx=5, pady=5)

    materialBox = ttk.Combobox(
        materialFrame,
        values=list(materials),
        state="readonly"
    )
    materialBox.grid(
        row=0, column=1,
        sticky="ew", padx=5, pady=5
    )

    ttk.Label(
        materialFrame,
        text="Quantity:"
    ).grid(row=1, column=0, padx=5, pady=5)

    quantityEntry = ttk.Entry(materialFrame)
    quantityEntry.grid(
        row=1, column=1,
        sticky="ew", padx=5, pady=5
    )

    materialFrame.columnconfigure(1, weight=1)

    requiredMaterialTableContainer = ttk.Frame(materialFrame)

    materialTable = ttk.Treeview(
        requiredMaterialTableContainer,
        columns=("Name", "Quantity", "Cost", "Total"),
        show="headings",
        height=5,
        selectmode="browse"
    )

    for column in ("Name", "Quantity", "Cost", "Total"):
        materialTable.heading(column, text=column)
        materialTable.column(
            column, width=120, anchor="center"
        )


    requiredMaterialTableContainer.grid(
        row=3,
        column=0,
        columnspan=3,
        sticky="ew",
        pady=5
    )

    requiredMaterialVerticalScrollbar = ttk.Scrollbar(
        requiredMaterialTableContainer,
        orient="vertical",
        command=materialTable.yview
    )

    requiredMaterialHorizontalScrollbar = ttk.Scrollbar(
        requiredMaterialTableContainer,
        orient="horizontal",
        command=materialTable.xview
    )

    materialTable.configure(
        yscrollcommand=requiredMaterialVerticalScrollbar.set,
        xscrollcommand=requiredMaterialHorizontalScrollbar.set
    )

    materialTable.grid(
        row=0, column=0, sticky="nsew"
    )

    requiredMaterialVerticalScrollbar.grid(
        row=0, column=1, sticky="ns"
    )

    requiredMaterialHorizontalScrollbar.grid(
        row=1, column=0, sticky="ew"
    )

    requiredMaterialTableContainer.rowconfigure(0, weight=1)
    requiredMaterialTableContainer.columnconfigure(0, weight=1)


    # Project cost calculation
    costFrame = ttk.LabelFrame(
        contentFrame,
        text="Project Cost Calculation",
        padding=10
    )
    costFrame.pack(fill="x", padx=25, pady=5)

    ttk.Label(
        costFrame,
        text="Total Employee Hours:"
    ).grid(row=0, column=0, padx=5, pady=5)

    hoursEntry = ttk.Entry(costFrame, width=15)
    hoursEntry.grid(row=0, column=1, padx=5, pady=5)
    ttk.Label(
        costFrame,
        text="Combined working hours for all assigned employees.",
        foreground="#64748B",
        wraplength=250
    ).grid(
        row=0,
        column=2,
        padx=10,
        pady=5,
        sticky="w"
    )
    ttk.Label(
        costFrame,
        text="Sales Tax Rate (%):"
    ).grid(row=1, column=0, padx=5, pady=5)

    taxEntry = ttk.Entry(costFrame, width=15)
    taxEntry.grid(row=1, column=1, padx=5, pady=5)
    taxEntry.insert(0, "7")

    resultNames = [
        "Labor Cost",
        "Material Cost",
        "Subtotal",
        "Sales Tax",
        "Total Project Cost"
    ]

    results = {}

    for row, name in enumerate(resultNames, start=2):
        results[name] = tk.StringVar(value="$0.00")

        ttk.Label(
            costFrame,
            text=name + ":",
            font=("Arial", 11, "bold")
        ).grid(
            row=row, column=0,
            sticky="w", padx=5, pady=5
        )

        ttk.Label(
            costFrame,
            textvariable=results[name],
            foreground="#27845B",
            font=("Arial", 12, "bold")
        ).grid(
            row=row, column=1,
            sticky="w", padx=5, pady=5
        )

    # Saved estimates
    savedFrame = ttk.LabelFrame(
        contentFrame,
        text="Created Estimates",
        padding=10
    )
    savedFrame.pack(fill="x", padx=25, pady=10)

    estimateColumns = (
        "ID", "Customer", "Date",
        "Labor", "Materials", "Tax", "Total"
    )

    estimateTableContainer = ttk.Frame(savedFrame)

    estimateTable = ttk.Treeview(
        estimateTableContainer,
        columns=estimateColumns,
        show="headings",
        height=10
    )

    for column in estimateColumns:
        estimateTable.heading(column, text=column)
        estimateTable.column(
            column, width=100, anchor="center"
        )


    estimateTableContainer.pack(
        fill="both",
        expand=True
    )

    estimateVerticalScrollbar = ttk.Scrollbar(
        estimateTableContainer,
        orient="vertical",
        command=estimateTable.yview
    )

    estimateHorizontalScrollbar = ttk.Scrollbar(
        estimateTableContainer,
        orient="horizontal",
        command=estimateTable.xview
    )

    estimateTable.configure(
        yscrollcommand=estimateVerticalScrollbar.set,
        xscrollcommand=estimateHorizontalScrollbar.set
    )

    estimateTable.grid(
        row=0, column=0, sticky="nsew"
    )

    estimateVerticalScrollbar.grid(
        row=0, column=1, sticky="ns"
    )

    estimateHorizontalScrollbar.grid(
        row=1, column=0, sticky="ew"
    )

    estimateTableContainer.rowconfigure(0, weight=1)
    estimateTableContainer.columnconfigure(0, weight=1)


    # Reset calculated results
    def resetResults(event=None):
        for variable in results.values():
            variable.set("Not calculated")

    # Refresh employee selection
    def refreshEmployeeOptions():
        employeeBox["values"] = [
            f"{e.employeeID} - "
            f"{e.firstName} {e.lastName}"
            for e in system.employeeList
        ]

    # Register employee using existing class
    def registerEmployee():
        try:
            firstName = entries["First Name"].get().strip()
            lastName = entries["Last Name"].get().strip()
            phone = entries["Phone Number"].get().strip()
            position = entries["Position"].get().strip()

            rate = Decimal(
                entries["Hourly Pay Rate ($)"].get().strip()
            )

            if not all([
                firstName, lastName, phone, position
            ]):
                raise ValueError(
                    "Complete all employee fields."
                )

            if not rate.is_finite() or rate < 0:
                raise ValueError("Invalid pay rate.")

            employeeID = max(
                system.employeeCount,
                max(
                    (e.employeeID + 1
                     for e in system.employeeList),
                    default=1000
                )
            )

            employee = system.Employee(
                employeeID,
                firstName,
                lastName,
                phone,
                position,
                rate
            )

            system.employeeList.append(employee)
            system.employeeCount = employeeID + 1

            refreshEmployeeOptions()

            for entry in entries.values():
                entry.delete(0, tk.END)

            messagebox.showinfo(
                "Success",
                "Employee registered successfully."
            )

        except (ValueError, InvalidOperation) as error:
            messagebox.showerror(
                "Invalid Input", str(error)
            )

    # Refresh assigned employee table
    def refreshEmployees():
        for item in employeeTable.get_children():
            employeeTable.delete(item)

        for employee in estimateEmployees:
            employeeTable.insert(
                "", "end",
                iid=str(employee.employeeID),
                values=(
                    employee.employeeID,
                    f"{employee.firstName} "
                    f"{employee.lastName}",
                    employee.position,
                    f"${employee.payRate:.2f}"
                )
            )

        resetResults()

    # Assign employee to estimate
    def assignEmployee():
        try:
            if not employeeBox.get():
                raise ValueError("Select an employee.")

            employeeID = int(
                employeeBox.get().split(" - ", 1)[0]
            )

            employee = next(
                (e for e in system.employeeList
                 if e.employeeID == employeeID),
                None
            )

            if employee is None:
                raise ValueError("Employee not found.")

            if any(
                e.employeeID == employeeID
                for e in estimateEmployees
            ):
                raise ValueError(
                    "Employee already assigned."
                )

            estimateEmployees.append(employee)
            refreshEmployees()

        except ValueError as error:
            messagebox.showerror(
                "Invalid Input", str(error)
            )

    def removeEmployee():
        selected = employeeTable.selection()

        if not selected:
            messagebox.showwarning(
                "Selection Required",
                "Select an employee."
            )
            return

        employeeID = int(selected[0])

        estimateEmployees[:] = [
            e for e in estimateEmployees
            if e.employeeID != employeeID
        ]

        refreshEmployees()

    # Refresh required materials
    def refreshMaterials():
        for item in materialTable.get_children():
            materialTable.delete(item)

        for index, material in enumerate(
            selectedMaterials
        ):
            materialTable.insert(
                "", "end",
                iid=str(index),
                values=(
                    material.name,
                    material.quantity,
                    f"${material.cost:.2f}",
                    f"${material.cost * material.quantity:.2f}"
                )
            )

        resetResults()

    # Add material to estimate
    def addRequiredMaterial():
        try:
            material = materials.get(materialBox.get())

            if material is None:
                raise ValueError("Select a material.")

            quantity = int(quantityEntry.get())

            if quantity <= 0:
                raise ValueError(
                    "Quantity must be positive."
                )

            if quantity > material.quantity:
                raise ValueError(
                    "Insufficient inventory."
                )

            if any(
                m.name == material.name
                for m in selectedMaterials
            ):
                raise ValueError(
                    "Material already added."
                )

            requiredMaterial = system.Material(
                material.name,
                quantity,
                material.cost
            )

            selectedMaterials.append(requiredMaterial)

            quantityEntry.delete(0, tk.END)
            refreshMaterials()

        except ValueError as error:
            messagebox.showerror(
                "Invalid Input", str(error)
            )

    def removeRequiredMaterial():
        selected = materialTable.selection()

        if not selected:
            messagebox.showwarning(
                "Selection Required",
                "Select a material."
            )
            return

        selectedMaterials.pop(int(selected[0]))
        refreshMaterials()

    # Create estimate using the existing Estimate class
    def buildEstimate():
        customer = customers.get(customerBox.get())

        if customer is None:
            raise ValueError("Select a customer.")

        if not estimateEmployees:
            raise ValueError(
                "Assign at least one employee."
            )

        totalHours = Decimal(
            hoursEntry.get().strip()
        )

        taxRate = Decimal(
            taxEntry.get().strip()
        )

        if not totalHours.is_finite() or totalHours <= 0:
            raise ValueError(
                "Total employee hours must be positive."
            )

        if not taxRate.is_finite():
            raise ValueError("Invalid tax rate.")

        if not 0 <= taxRate <= 100:
            raise ValueError(
                "Tax rate must be between 0 and 100."
            )

        numHours = (
            totalHours / Decimal(len(estimateEmployees))
        )

        estimateID = max(
            system.estimateCount,
            max(
                (
                    estimate.estimateID + 1
                    for estimate in system.estimateList
                ),
                default=1000
            )
        )

        estimate = system.Estimate(
            estimateID,
            customer.customerID,
            list(estimateEmployees),
            numHours,
            list(selectedMaterials),
            taxRate
        )

        return estimate


    # Display calculated costs
    def displayCosts(estimate):
        subtotal = (
            estimate.laborCost +
            estimate.materialCost
        )

        results["Labor Cost"].set(
            f"${estimate.laborCost:,.2f}"
        )

        results["Material Cost"].set(
            f"${estimate.materialCost:,.2f}"
        )

        results["Subtotal"].set(
            f"${subtotal:,.2f}"
        )

        results["Sales Tax"].set(
            f"${estimate.salesTax:,.2f}"
        )

        results["Total Project Cost"].set(
            f"${estimate.totalCost:,.2f}"
        )

    def calculateProject():
        try:
            estimate = buildEstimate()
            displayCosts(estimate)

        except (
            ValueError, InvalidOperation,
            TypeError, OverflowError
        ) as error:
            resetResults()
            messagebox.showerror(
                "Calculation Error", str(error)
            )

    # Refresh saved estimates
    def refreshEstimates():
        for item in estimateTable.get_children():
            estimateTable.delete(item)

        for estimate in createdEstimates:
            estimateTable.insert(
                "", "end",
                values=(
                    estimate.estimateID,
                    estimate.customerID,
                    estimate.estimateDate,
                    f"${estimate.laborCost:,.2f}",
                    f"${estimate.materialCost:,.2f}",
                    f"${estimate.salesTax:,.2f}",
                    f"${estimate.totalCost:,.2f}"
                )
            )

    def createEstimate():
        try:
            estimate = buildEstimate()

            # Save to the shared estimate collection
            system.estimateList.append(estimate)

            # Update the shared estimate counter
            system.estimateCount = (
                estimate.estimateID + 1
            )

            displayCosts(estimate)
            refreshEstimates()

            messagebox.showinfo(
                "Success",
                f"Estimate {estimate.estimateID} "
                "created successfully."
            )

        except (
            ValueError, InvalidOperation,
            TypeError, OverflowError
        ) as error:
            messagebox.showerror(
                "Estimate Error", str(error)
            )


    # Employee buttons
    ttk.Button(
        employeeFrame,
        text="Register Employee",
        command=registerEmployee
    ).grid(
        row=3, column=0,
        columnspan=4, pady=10
    )

    ttk.Button(
        assignedFrame,
        text="Assign Employee",
        command=assignEmployee
    ).pack(pady=5)

    ttk.Button(
        assignedFrame,
        text="Remove Selected Employee",
        command=removeEmployee
    ).pack(pady=5)

    # Material buttons
    ttk.Button(
        materialFrame,
        text="Add Material",
        command=addRequiredMaterial
    ).grid(row=2, column=1, pady=5)

    ttk.Button(
        materialFrame,
        text="Remove Selected Material",
        command=removeRequiredMaterial
    ).grid(
        row=4, column=0,
        columnspan=3, pady=5
    )

    # Calculation buttons
    ttk.Button(
        costFrame,
        text="Calculate Project Costs",
        command=calculateProject
    ).grid(
        row=7, column=0,
        padx=5, pady=15
    )

    ttk.Button(
        costFrame,
        text="Create Estimate",
        command=createEstimate
    ).grid(
        row=7, column=1,
        padx=5, pady=15
    )

    hoursEntry.bind("<KeyRelease>", resetResults)
    taxEntry.bind("<KeyRelease>", resetResults)
    customerBox.bind(
        "<<ComboboxSelected>>", resetResults
    )

    refreshEmployeeOptions()
    refreshEmployees()
    refreshMaterials()
    refreshEstimates()

    updateContentSize()



# Placeholder for other pages
def showPage(pageName):
    clearContent()

    tk.Label(
        contentFrame,
        text=pageName,
        font=("Arial", 22, "bold"),
        bg="#F4F6F9",
        fg="#20364E"
    ).pack(pady=30)

    tk.Label(
        contentFrame,
        text="This section is under development.",
        font=("Arial", 12),
        bg="#F4F6F9"
    ).pack(pady=10)


# Job Scheduling page
def showJobs():
    clearContent()

    ttk.Label(
        contentFrame,
        text="Job Scheduling",
        font=("Arial", 24, "bold")
    ).pack(anchor="w", padx=20, pady=15)

    formFrame = ttk.LabelFrame(
        contentFrame,
        text="Schedule Painting Project",
        padding=15
    )

    formFrame.pack(fill="x", padx=20, pady=10)

    fields = [
        "Job ID:",
        "Project Name:",
        "Painter:",
        "Start Date (YYYY-MM-DD):",
        "Completion Date (YYYY-MM-DD):"
    ]

    entries = {}

    for row, field in enumerate(fields):
        ttk.Label(
            formFrame,
            text=field
        ).grid(
            row=row,
            column=0,
            sticky="w",
            padx=5,
            pady=6
        )

        entry = ttk.Entry(formFrame, width=35)

        entry.grid(
            row=row,
            column=1,
            sticky="ew",
            padx=5,
            pady=6
        )

        entries[field] = entry

        formFrame.columnconfigure(1, weight=1)

    def nextJobID():
        return max(
            (job.job_id for job in scheduledJobs),
            default=100
        ) + 1

    entries["Job ID:"].insert(
        0, str(nextJobID())
    )

    entries["Start Date (YYYY-MM-DD):"].insert(
        0, date.today().isoformat()
    )

    # Scheduled projects table
    tableFrame = ttk.LabelFrame(
        contentFrame,
        text="Scheduled Projects",
        padding=10
    )

    tableFrame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )

    columns = (
        "id",
        "project",
        "painter",
        "start",
        "completion"
    )

    jobTable = ttk.Treeview(
        tableFrame,
        columns=columns,
        show="headings",
        height=8
    )

    headings = [
        ("id", "Job ID", 70),
        ("project", "Project Name", 180),
        ("painter", "Painter", 140),
        ("start", "Start Date", 110),
        ("completion", "Completion Date", 120)
    ]

    for column, heading, width in headings:
        jobTable.heading(column, text=heading)

        jobTable.column(
            column,
            width=width,
            anchor="center"
        )

    jobCount = tk.StringVar()

    ttk.Label(
        tableFrame,
        textvariable=jobCount
    ).pack(side="bottom", anchor="w", pady=5)


    # Horizontal scrollbar
    jobHorizontalScrollbar = ttk.Scrollbar(
        tableFrame,
        orient="horizontal",
        command=jobTable.xview
    )

    jobHorizontalScrollbar.pack(
        side="bottom",
        fill="x"
    )

    # Vertical scrollbar
    jobScrollbar = ttk.Scrollbar(
        tableFrame,
        orient="vertical",
        command=jobTable.yview
    )

    jobScrollbar.pack(
        side="right",
        fill="y"
    )

    # Connect both scrollbars
    jobTable.configure(
        yscrollcommand=jobScrollbar.set,
        xscrollcommand=jobHorizontalScrollbar.set
    )

    jobTable.pack(
        side="left",
        fill="both",
        expand=True
    )


    def refreshJobTable():
        for item in jobTable.get_children():
            jobTable.delete(item)

        for job in scheduledJobs:
            jobTable.insert(
                "",
                "end",
                values=(
                    job.job_id,
                    job.project_name,
                    job.painter,
                    job.start_date,
                    job.completion_date
                )
            )

        jobCount.set(
            f"Total scheduled projects: "
            f"{len(scheduledJobs)}"
        )

    def scheduleJob():
        try:
            jobID = int(
                entries["Job ID:"].get()
            )

            projectName = entries[
                "Project Name:"
            ].get().strip()

            painter = entries[
                "Painter:"
            ].get().strip()

            startDate = date.fromisoformat(
                entries[
                    "Start Date (YYYY-MM-DD):"
                ].get().strip()
            )

            completionDate = date.fromisoformat(
                entries[
                    "Completion Date (YYYY-MM-DD):"
                ].get().strip()
            )

            if jobID <= 0:
                raise ValueError(
                    "Job ID must be positive."
                )

            if not projectName or not painter:
                raise ValueError(
                    "Please complete all fields."
                )

            if completionDate < startDate:
                raise ValueError(
                    "Completion date cannot be "
                    "before the start date."
                )

            if any(
                job.job_id == jobID
                for job in scheduledJobs
            ):
                raise ValueError(
                    "Job ID already exists."
                )

            # Use the existing PaintingJob class
            newJob = jobModule.PaintingJob(
                jobID,
                projectName,
                painter,
                startDate.isoformat(),
                completionDate.isoformat()
            )

            scheduledJobs.append(newJob)

            refreshJobTable()

            for entry in entries.values():
                entry.delete(0, tk.END)

            entries["Job ID:"].insert(
                0, str(nextJobID())
            )

            entries[
                "Start Date (YYYY-MM-DD):"
            ].insert(
                0, date.today().isoformat()
            )

            messagebox.showinfo(
                "Success",
                "Painting project scheduled successfully."
            )

        except ValueError as error:
            messagebox.showerror(
                "Invalid Input",
                str(error)
            )

    ttk.Button(
        formFrame,
        text="Schedule Project",
        command=scheduleJob
    ).grid(
        row=len(fields),
        column=0,
        columnspan=2,
        pady=15
    )

    refreshJobTable()
    updateContentSize()


# Materials Tracking page
def showMaterials():
    clearContent()

    ttk.Label(
        contentFrame,
        text="Materials Tracking",
        font=("Arial", 24, "bold")
    ).pack(anchor="w", padx=20, pady=15)

    # Add material form
    formFrame = ttk.LabelFrame(
        contentFrame,
        text="Add Material",
        padding=15
    )
    formFrame.pack(fill="x", padx=20, pady=10)

    ttk.Label(
        formFrame,
        text="Material Name:"
    ).grid(row=0, column=0, sticky="w", pady=5)

    nameEntry = ttk.Entry(formFrame, width=35)
    nameEntry.grid(
        row=0, column=1, sticky="ew",
        padx=10, pady=5
    )

    ttk.Label(
        formFrame,
        text="Quantity:"
    ).grid(row=1, column=0, sticky="w", pady=5)


    quantityEntry = ttk.Entry(formFrame, width=35)
    quantityEntry.grid(
        row=1, column=1, sticky="ew",
        padx=10, pady=5
    )

    ttk.Label(
        formFrame,
        text="Unit Cost ($):"
    ).grid(row=2, column=0, sticky="w", pady=5)

    costEntry = ttk.Entry(formFrame, width=35)
    costEntry.grid(
        row=2, column=1, sticky="ew",
        padx=10, pady=5
    )

    formFrame.columnconfigure(1, weight=1)


    # Inventory table
    tableFrame = ttk.LabelFrame(
        contentFrame,
        text="Current Inventory",
        padding=10
    )
    tableFrame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )

    columns = (
        "name",
        "quantity",
        "cost",
        "value",
        "status"
    )

    materialTable = ttk.Treeview(
        tableFrame,
        columns=columns,
        show="headings",
        height=8,
        selectmode="browse"
    )

    materialTable.heading("name", text="Material Name")
    materialTable.heading("quantity", text="Quantity")
    materialTable.heading("status", text="Stock Status")
    materialTable.heading("cost", text="Unit Cost")
    materialTable.heading("value", text="Inventory Value")
    materialTable.column("name", width=220)
    materialTable.column(
        "quantity", width=120, anchor="center"
    )
    materialTable.column(
        "status", width=150, anchor="center"
    )
    materialTable.column(
        "cost", width=100, anchor="center"
    )

    materialTable.column(
        "value", width=120, anchor="center"
    )

    # Inventory status colors
    materialTable.tag_configure(
        "available", background="#E4F4E8"
    )
    materialTable.tag_configure(
        "low", background="#FFF4D6"
    )
    materialTable.tag_configure(
        "empty", background="#FCE8E8"
    )

    inventoryCount = tk.StringVar()

    # Material usage controls
    usageFrame = ttk.LabelFrame(
        tableFrame,
        text="Record Material Usage",
        padding=10
    )
    usageFrame.pack(
        side="bottom", fill="x", pady=10
    )

    ttk.Label(
        usageFrame,
        text="Quantity Used:"
    ).grid(row=0, column=0, padx=5, pady=5)

    usageEntry = ttk.Entry(usageFrame, width=15)
    usageEntry.grid(
        row=0, column=1, padx=5, pady=5
    )

    ttk.Label(
        tableFrame,
        textvariable=inventoryCount
    ).pack(side="bottom", anchor="w", pady=5)


    # Horizontal scrollbar
    materialHorizontalScrollbar = ttk.Scrollbar(
        tableFrame,
        orient="horizontal",
        command=materialTable.xview
    )

    materialHorizontalScrollbar.pack(
        side="bottom",
        fill="x"
    )

    # Vertical scrollbar
    materialScrollbar = ttk.Scrollbar(
        tableFrame,
        orient="vertical",
        command=materialTable.yview
    )

    materialScrollbar.pack(
        side="right",
        fill="y"
    )

    # Connect both scrollbars
    materialTable.configure(
        yscrollcommand=materialScrollbar.set,
        xscrollcommand=materialHorizontalScrollbar.set
    )

    materialTable.pack(
        side="left",
        fill="both",
        expand=True
    )


    def refreshMaterialTable():
        for item in materialTable.get_children():
            materialTable.delete(item)

        for index, material in enumerate(trackedMaterials):

            if material.quantity == 0:
                status = "Out of Stock"
                tag = "empty"

            elif material.quantity <= 10:
                status = "Low Stock"
                tag = "low"

            else:
                status = "In Stock"
                tag = "available"

            materialTable.insert(
                "",
                "end",
                iid=str(index),
            values=(
                material.name,
                material.quantity,
                f"${material.cost:,.2f}",
                f"${material.cost * material.quantity:,.2f}",
                status
            ),
                tags=(tag,)
            )

        inventoryCount.set(
            f"Total material types: "
            f"{len(trackedMaterials)}"
        )

 
    # Add a new material
    def addMaterial():
        try:
            name = nameEntry.get().strip()
            quantity = int(quantityEntry.get())
            cost = float(costEntry.get())

            if not name:
                raise ValueError(
                    "Material name is required."
                )

            if quantity <= 0:
                raise ValueError(
                    "Quantity must be positive."
                )

            if not math.isfinite(cost) or cost < 0:
                raise ValueError(
                    "Enter a valid unit cost."
                )

            if any(
                material.name.lower() == name.lower()
                for material in trackedMaterials
            ):
                raise ValueError(
                    "Material already exists."
                )

            # Use the updated Material class
            newMaterial = system.Material(
                name,
                quantity,
                cost
            )

            trackedMaterials.append(newMaterial)

            refreshMaterialTable()

            nameEntry.delete(0, tk.END)
            quantityEntry.delete(0, tk.END)
            costEntry.delete(0, tk.END)

            messagebox.showinfo(
                "Success",
                "Material added successfully."
            )

        except ValueError as error:
            messagebox.showerror(
                "Invalid Input",
                str(error)
            )



    # Record material usage
    def recordUsage():
        selected = materialTable.selection()

        if not selected:
            messagebox.showwarning(
                "Selection Required",
                "Please select a material."
            )
            return

        try:
            amount = int(usageEntry.get())

            if amount <= 0:
                raise ValueError(
                    "Usage quantity must be positive."
                )

            material = trackedMaterials[
                int(selected[0])
            ]

            if amount > material.quantity:
                raise ValueError(
                    "Insufficient inventory."
                )

            # Use Cecilia's existing method
            with redirect_stdout(io.StringIO()):
                material.use_material(amount)

            refreshMaterialTable()
            usageEntry.delete(0, tk.END)

            messagebox.showinfo(
                "Success",
                "Material usage recorded successfully."
            )

        except ValueError as error:
            messagebox.showerror(
                "Invalid Input",
                str(error)
            )

    ttk.Button(
        formFrame,
        text="Add Material",
        command=addMaterial
    ).grid(
        row=3,
        column=0,
        columnspan=2,
        pady=15
    )

    ttk.Button(
        usageFrame,
        text="Record Usage",
        command=recordUsage
    ).grid(
        row=0,
        column=2,
        padx=5,
        pady=5
    )

    refreshMaterialTable()
    updateContentSize()


# Reports page
def showReports():
    clearContent()

    tk.Label(
        contentFrame,
        text="Generate Reports",
        font=("Arial", 22, "bold"),
        bg="#F4F6F9",
        fg="#20364E"
    ).pack(pady=(20, 5))

    tk.Label(
        contentFrame,
        text="Business Performance and Project Reports",
        font=("Arial", 12),
        bg="#F4F6F9",
        fg="#526477"
    ).pack(pady=(0, 15))

    # Create report tabs
    reportNotebook = ttk.Notebook(contentFrame)

    reportNotebook.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )

    completedFrame = ttk.Frame(
        reportNotebook,
        padding=15
    )

    upcomingFrame = ttk.Frame(
        reportNotebook,
        padding=15
    )

    revenueFrame = ttk.Frame(
        reportNotebook,
        padding=15
    )

    profitabilityFrame = ttk.Frame(
        reportNotebook,
        padding=15
    )

    reportNotebook.add(
        completedFrame,
        text="Completed Jobs"
    )

    reportNotebook.add(
        upcomingFrame,
        text="Upcoming Jobs"
    )

    reportNotebook.add(
        revenueFrame,
        text="Monthly Revenue"
    )

    reportNotebook.add(
        profitabilityFrame,
        text="Project Profitability"
    )

    # Create a reusable job report table
    def createJobReport(parent, title, description, reportFunction):

        ttk.Label(
            parent,
            text=title,
            font=("Arial", 16, "bold")
        ).pack(pady=(5, 10))

        ttk.Label(
            parent,
            text=description,
            wraplength=650,
            justify="left"
        ).pack(pady=(0, 15))

        # Report summary
        summaryLabel = ttk.Label(
            parent,
            text="Total Jobs: 0",
            font=("Arial", 12, "bold")
        )

        summaryLabel.pack(
            anchor="w",
            pady=5
        )

        # Job report table
        tableFrame = ttk.Frame(parent)

        tableFrame.pack(
            fill="both",
            expand=True,
            pady=10
        )

        tableFrame.columnconfigure(0, weight=1)
        tableFrame.rowconfigure(0, weight=1)

        columns = (
            "Job ID",
            "Project Name",
            "Painter",
            "Start Date",
            "Completion Date",
            "Status"
        )

        reportTable = ttk.Treeview(
            tableFrame,
            columns=columns,
            show="headings",
            height=12
        )

        columnWidths = {
            "Job ID": 65,
            "Project Name": 160,
            "Painter": 120,
            "Start Date": 100,
            "Completion Date": 120,
            "Status": 100
        }

        for column in columns:
            reportTable.heading(
                column,
                text=column
            )

            reportTable.column(
                column,
                width=columnWidths[column],
                anchor="center"
            )

        # Vertical scrollbar
        verticalScrollbar = ttk.Scrollbar(
            tableFrame,
            orient="vertical",
            command=reportTable.yview
        )

        # Horizontal scrollbar
        horizontalScrollbar = ttk.Scrollbar(
            tableFrame,
            orient="horizontal",
            command=reportTable.xview
        )

        reportTable.configure(
            yscrollcommand=verticalScrollbar.set,
            xscrollcommand=horizontalScrollbar.set
        )

        reportTable.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        verticalScrollbar.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        horizontalScrollbar.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        # Report row colors
        reportTable.tag_configure(
            "Completed",
            background="#E3F3E9",
            foreground="#27845B"
        )

        reportTable.tag_configure(
            "Upcoming",
            background="#E4EFFA",
            foreground="#376DA3"
        )

        emptyLabel = ttk.Label(
            parent,
            text=""
        )

        emptyLabel.pack(pady=5)

        # Refresh report using current application data
        def refreshReport():
            for item in reportTable.get_children():
                reportTable.delete(item)

            try:
                referenceDate = date.today()

                jobs = reportFunction(
                    scheduledJobs,
                    referenceDate
                )

                for job in jobs:
                    status = reports.getJobStatus(
                        job,
                        referenceDate
                    )

                    reportTable.insert(
                        "",
                        "end",
                        values=(
                            job.job_id,
                            job.project_name,
                            job.painter,
                            job.start_date,
                            job.completion_date,
                            status
                        ),
                        tags=(status,)
                    )

                summaryLabel.config(
                    text=f"Total Jobs: {len(jobs)}"
                )

                if not jobs:
                    emptyLabel.config(
                        text="No matching jobs found."
                    )
                else:
                    emptyLabel.config(text="")

            except (ValueError, TypeError) as error:
                summaryLabel.config(
                    text="Total Jobs: N/A"
                )

                emptyLabel.config(
                    text="Unable to generate report."
                )

                messagebox.showerror(
                    "Report Error",
                    str(error)
                )

            updateContentSize()

        ttk.Button(
            parent,
            text="Refresh Report",
            command=refreshReport
        ).pack(pady=10)

        refreshReport()

    # Completed Jobs Report
    createJobReport(
        completedFrame,
        "Completed Jobs Report",
        "Projects with scheduled completion dates before today. "
        "Completion is based on scheduling dates.",
        reports.getCompletedJobs
    )

    # Upcoming Jobs Report
    createJobReport(
        upcomingFrame,
        "Upcoming Jobs Report",
        "Projects scheduled to start after today's date.",
        reports.getUpcomingJobs
    )

    updateContentSize()


    # Monthly Revenue Report
    ttk.Label(
        revenueFrame,
        text="Monthly Revenue Report",
        font=("Arial", 16, "bold")
    ).pack(pady=(5, 10))

    ttk.Label(
        revenueFrame,
        text=(
            "View monthly billed revenue, sales tax, "
            "and invoice payment statistics."
        ),
        wraplength=650,
        justify="left"
    ).pack(pady=(0, 10))

    # Month and year selection
    filterFrame = ttk.LabelFrame(
        revenueFrame,
        text="Select Reporting Period",
        padding=10
    )

    filterFrame.pack(
        fill="x",
        pady=10
    )

    months = [
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December"
    ]

    currentDate = date.today()

    ttk.Label(
        filterFrame,
        text="Month:"
    ).grid(
        row=0,
        column=0,
        padx=5,
        pady=5
    )

    monthCombo = ttk.Combobox(
        filterFrame,
        values=months,
        state="readonly",
        width=15
    )

    monthCombo.grid(
        row=0,
        column=1,
        padx=5,
        pady=5
    )

    monthCombo.current(currentDate.month - 1)

    ttk.Label(
        filterFrame,
        text="Year:"
    ).grid(
        row=0,
        column=2,
        padx=5,
        pady=5
    )

    yearEntry = ttk.Entry(
        filterFrame,
        width=10
    )

    yearEntry.grid(
        row=0,
        column=3,
        padx=5,
        pady=5
    )

    yearEntry.insert(
        0,
        str(currentDate.year)
    )

    # Financial summary cards
    revenueStatsFrame = ttk.Frame(revenueFrame)

    revenueStatsFrame.pack(
        fill="x",
        pady=10
    )

    for column in range(2):
        revenueStatsFrame.columnconfigure(
            column,
            weight=1
        )

    revenueLabels = {}

    def createRevenueCard(
        title,
        key,
        color,
        row,
        column
    ):
        card = tk.Frame(
            revenueStatsFrame,
            bg="white",
            highlightbackground="#DCE2E8",
            highlightthickness=1
        )

        card.grid(
            row=row,
            column=column,
            padx=5,
            pady=5,
            sticky="nsew"
        )

        tk.Frame(
            card,
            bg=color,
            height=4
        ).pack(fill="x")

        tk.Label(
            card,
            text=title,
            font=("Arial", 11),
            bg="white",
            fg="#526477"
        ).pack(pady=(10, 5))

        valueLabel = tk.Label(
            card,
            text="0",
            font=("Arial", 20, "bold"),
            bg="white",
            fg=color
        )

        valueLabel.pack(pady=(0, 10))

        revenueLabels[key] = valueLabel

    createRevenueCard(
        "Billed Revenue",
        "billedRevenue",
        "#27845B",
        0, 0
    )

    createRevenueCard(
        "Total Invoiced",
        "totalInvoiced",
        "#20364E",
        0, 1
    )

    createRevenueCard(
        "Sales Tax",
        "salesTax",
        "#376DA3",
        1, 0
    )

    createRevenueCard(
        "Total Invoices",
        "totalInvoices",
        "#20364E",
        1, 1
    )

    # Payment status breakdown
    paymentFrame = ttk.LabelFrame(
        revenueFrame,
        text="Invoice Payment Breakdown",
        padding=10
    )

    paymentFrame.pack(
        fill="both",
        expand=True,
        pady=10
    )

    paymentColumns = (
        "Payment Status",
        "Invoice Count",
        "Invoice Total"
    )

    paymentTable = ttk.Treeview(
        paymentFrame,
        columns=paymentColumns,
        show="headings",
        height=4
    )

    for column in paymentColumns:
        paymentTable.heading(
            column,
            text=column
        )

        paymentTable.column(
            column,
            width=160,
            anchor="center"
        )

    paymentTable.pack(
        fill="both",
        expand=True
    )

    paymentTable.tag_configure(
        "Paid",
        background="#E3F3E9",
        foreground="#27845B"
    )

    paymentTable.tag_configure(
        "Unpaid",
        background="#FBE7E7",
        foreground="#A94442"
    )

    paymentTable.tag_configure(
        "Partially Paid",
        background="#FFF1D6",
        foreground="#B7791F"
    )

    revenuePeriodLabel = ttk.Label(
        revenueFrame,
        text="",
        font=("Arial", 11, "bold")
    )

    revenuePeriodLabel.pack(pady=5)

    # Explain report limitations
    ttk.Label(
        revenueFrame,
        text=(
            "Note: Revenue is grouped by invoice date. "
            "Billed revenue excludes sales tax. "
            "Payment status totals represent full invoice "
            "values, not actual monthly cash receipts. "
            "Partial payment amounts are not tracked."
        ),
        wraplength=650,
        justify="left"
    ).pack(pady=10)

    # Generate monthly revenue report
    def refreshRevenueReport():
        try:
            year = int(yearEntry.get().strip())
            month = monthCombo.current() + 1

            report = reports.getMonthlyRevenue(
                system.invoiceList,
                year,
                month
            )

            for key, label in revenueLabels.items():
                value = report[key]

                if key == "totalInvoices":
                    label.config(text=str(value))
                else:
                    label.config(
                        text=f"${value:,.2f}"
                    )

            for item in paymentTable.get_children():
                paymentTable.delete(item)

            paymentRows = [
                (
                    "Paid",
                    report["paidInvoices"],
                    report["paidAmount"]
                ),
                (
                    "Unpaid",
                    report["unpaidInvoices"],
                    report["unpaidAmount"]
                ),
                (
                    "Partially Paid",
                    report["partiallyPaidInvoices"],
                    report["partiallyPaidAmount"]
                )
            ]

            for status, count, amount in paymentRows:
                paymentTable.insert(
                    "",
                    "end",
                    values=(
                        status,
                        count,
                        f"${amount:,.2f}"
                    ),
                    tags=(status,)
                )

            revenuePeriodLabel.config(
                text=(
                    f"Reporting Period: "
                    f"{months[month - 1]} {year}"
                )
            )

            updateContentSize()

        except (
            ValueError,
            TypeError,
            InvalidOperation
        ) as error:
            messagebox.showerror(
                "Report Error",
                str(error)
            )

    ttk.Button(
        filterFrame,
        text="Generate Report",
        command=refreshRevenueReport
    ).grid(
        row=0,
        column=4,
        padx=10,
        pady=5
    )

    refreshRevenueReport()


    # Project Profitability Report
    ttk.Label(
        profitabilityFrame,
        text="Estimated Project Profitability",
        font=("Arial", 16, "bold")
    ).pack(pady=(5, 10))

    ttk.Label(
        profitabilityFrame,
        text=(
            "Compare billed revenue with estimated "
            "labor and material costs."
        ),
        wraplength=650,
        justify="left"
    ).pack(pady=(0, 10))

    # Project selection
    profitFilterFrame = ttk.LabelFrame(
        profitabilityFrame,
        text="Select Project Records",
        padding=15
    )

    profitFilterFrame.pack(
        fill="x",
        pady=10
    )

    profitFilterFrame.columnconfigure(
        1,
        weight=1
    )

    customerMap = {
        (
            f"{customer.customerID} - "
            f"{customer.firstName} {customer.lastName}"
        ): customer
        for customer in system.customerList
    }

    invoiceMap = {}
    estimateMap = {}

    # Customer selection
    ttk.Label(
        profitFilterFrame,
        text="Customer:"
    ).grid(
        row=0,
        column=0,
        padx=5,
        pady=5,
        sticky="w"
    )

    profitCustomerCombo = ttk.Combobox(
        profitFilterFrame,
        values=list(customerMap.keys()),
        state="readonly",
        width=45
    )

    profitCustomerCombo.grid(
        row=0,
        column=1,
        padx=5,
        pady=5,
        sticky="ew"
    )

    # Invoice selection
    ttk.Label(
        profitFilterFrame,
        text="Invoice:"
    ).grid(
        row=1,
        column=0,
        padx=5,
        pady=5,
        sticky="w"
    )

    profitInvoiceCombo = ttk.Combobox(
        profitFilterFrame,
        state="readonly",
        width=45
    )

    profitInvoiceCombo.grid(
        row=1,
        column=1,
        padx=5,
        pady=5,
        sticky="ew"
    )

    # Estimate selection
    ttk.Label(
        profitFilterFrame,
        text="Estimate:"
    ).grid(
        row=2,
        column=0,
        padx=5,
        pady=5,
        sticky="w"
    )

    profitEstimateCombo = ttk.Combobox(
        profitFilterFrame,
        state="readonly",
        width=45
    )

    profitEstimateCombo.grid(
        row=2,
        column=1,
        padx=5,
        pady=5,
        sticky="ew"
    )

    # Profitability summary cards
    profitStatsFrame = ttk.Frame(
        profitabilityFrame
    )

    profitStatsFrame.pack(
        fill="x",
        pady=10
    )

    for column in range(2):
        profitStatsFrame.columnconfigure(
            column,
            weight=1
        )

    profitLabels = {}

    def createProfitCard(
        title,
        key,
        color,
        row,
        column
    ):
        card = tk.Frame(
            profitStatsFrame,
            bg="white",
            highlightbackground="#DCE2E8",
            highlightthickness=1
        )

        card.grid(
            row=row,
            column=column,
            padx=5,
            pady=5,
            sticky="nsew"
        )

        tk.Frame(
            card,
            bg=color,
            height=4
        ).pack(fill="x")

        tk.Label(
            card,
            text=title,
            font=("Arial", 11),
            bg="white",
            fg="#526477"
        ).pack(pady=(10, 5))

        valueLabel = tk.Label(
            card,
            text="--",
            font=("Arial", 20, "bold"),
            bg="white",
            fg=color
        )

        valueLabel.pack(pady=(0, 10))

        profitLabels[key] = valueLabel

    createProfitCard(
        "Billed Revenue",
        "revenue",
        "#376DA3",
        0, 0
    )

    createProfitCard(
        "Total Estimated Cost",
        "totalCost",
        "#20364E",
        0, 1
    )

    createProfitCard(
        "Labor Cost",
        "laborCost",
        "#376DA3",
        1, 0
    )

    createProfitCard(
        "Material Cost",
        "materialCost",
        "#B7791F",
        1, 1
    )

    createProfitCard(
        "Estimated Profit",
        "profit",
        "#27845B",
        2, 0
    )

    createProfitCard(
        "Profit Margin",
        "profitMargin",
        "#27845B",
        2, 1
    )

    # Profitability status
    profitStatusLabel = tk.Label(
        profitabilityFrame,
        text="Select project records",
        font=("Arial", 16, "bold"),
        fg="#526477"
    )

    profitStatusLabel.pack(pady=10)

    profitDetailsLabel = ttk.Label(
        profitabilityFrame,
        text="",
        wraplength=650,
        justify="center"
    )

    profitDetailsLabel.pack(pady=5)

    # Explain report limitations
    ttk.Label(
        profitabilityFrame,
        text=(
            "Note: Profitability is estimated using billed "
            "revenue before sales tax and estimated costs. "
            "Select an invoice and estimate for the same "
            "project. Records are not automatically linked "
            "by Job ID. Actual project expenses and cash "
            "receipts are not included."
        ),
        wraplength=650,
        justify="left"
    ).pack(pady=10)

    # Clear previous report results
    def clearProfitReport(event=None):
        for label in profitLabels.values():
            label.config(text="--")

        profitStatusLabel.config(
            text="Select project records",
            fg="#526477"
        )

        profitDetailsLabel.config(text="")

    # Load invoices and estimates for selected customer
    def loadProfitRecords(event=None):
        invoiceMap.clear()
        estimateMap.clear()

        profitInvoiceCombo.set("")
        profitEstimateCombo.set("")

        clearProfitReport()

        customer = customerMap.get(
            profitCustomerCombo.get()
        )

        if customer is not None:
            for invoice in system.invoiceList:
                if invoice.customerID == customer.customerID:
                    label = (
                        f"Invoice {invoice.invoiceID} | "
                        f"${invoice.subtotal:,.2f} | "
                        f"{invoice.paymentStatus}"
                    )

                    invoiceMap[label] = invoice

            for estimate in system.estimateList:
                if estimate.customerID == customer.customerID:
                    label = (
                        f"Estimate {estimate.estimateID} | "
                        f"${estimate.totalCost:,.2f}"
                    )

                    estimateMap[label] = estimate

        profitInvoiceCombo.config(
            values=list(invoiceMap.keys())
        )

        profitEstimateCombo.config(
            values=list(estimateMap.keys())
        )

        if not invoiceMap or not estimateMap:
            profitStatusLabel.config(
                text="No matching invoices or estimates",
                fg="#B7791F"
            )

    # Generate profitability report
    def refreshProfitReport():
        clearProfitReport()

        invoice = invoiceMap.get(
            profitInvoiceCombo.get()
        )

        estimate = estimateMap.get(
            profitEstimateCombo.get()
        )

        if invoice is None or estimate is None:
            messagebox.showwarning(
                "Missing Information",
                "Please select a customer, invoice, and estimate."
            )
            return

        try:
            report = reports.getProjectProfitability(
                invoice,
                estimate
            )

            for key, label in profitLabels.items():
                value = report[key]

                if key == "profitMargin":
                    if value is None:
                        label.config(text="N/A")
                    else:
                        label.config(
                            text=f"{value:,.2f}%"
                        )
                else:
                    label.config(
                        text=f"${value:,.2f}"
                    )

            status = report["status"]

            statusColors = {
                "Profitable": "#27845B",
                "Loss": "#A94442",
                "Break Even": "#B7791F"
            }

            color = statusColors[status]

            profitStatusLabel.config(
                text=status,
                fg=color
            )

            profitLabels["profit"].config(
                fg=color
            )

            profitLabels["profitMargin"].config(
                fg=color
            )

            profitDetailsLabel.config(
                text=(
                    f"Customer ID: {report['customerID']} | "
                    f"Invoice ID: {report['invoiceID']} | "
                    f"Estimate ID: {report['estimateID']}\n"
                    f"Payment Status: {report['paymentStatus']}"
                )
            )

            updateContentSize()

        except (
            ValueError,
            TypeError,
            InvalidOperation
        ) as error:
            messagebox.showerror(
                "Report Error",
                str(error)
            )

    # Selection events
    profitCustomerCombo.bind(
        "<<ComboboxSelected>>",
        loadProfitRecords
    )

    profitInvoiceCombo.bind(
        "<<ComboboxSelected>>",
        clearProfitReport
    )

    profitEstimateCombo.bind(
        "<<ComboboxSelected>>",
        clearProfitReport
    )

    ttk.Button(
        profitFilterFrame,
        text="Calculate Profitability",
        command=refreshProfitReport
    ).grid(
        row=3,
        column=0,
        columnspan=2,
        pady=10
    )

    if customerMap:
        profitCustomerCombo.current(0)
        loadProfitRecords()
    else:
        profitStatusLabel.config(
            text="No customers available",
            fg="#B7791F"
        )

    updateContentSize()

# Navigation options
menuOptions = {
    "Dashboard": showDashboard,
    "Customer Management": showCustomers,
    "Estimate Management": showEstimates,
    "Job Scheduling": showJobs,
    "Materials Tracking": showMaterials,
    "Invoice Generation": showInvoices,
    "Generate Reports": showReports
}


# Navigation buttons
for option, function in menuOptions.items():
    tk.Button(
        sidebar,
        text=option,
        font=("Arial", 11),
        bg="#293F56",
        fg="white",
        activebackground="#527DA4",
        activeforeground="white",
        relief="flat",
        anchor="w",
        padx=15,
        pady=12,
        command=function
    ).pack(fill="x", padx=5, pady=3)


# Exit button
tk.Button(
    sidebar,
    text="Exit",
    font=("Arial", 11),
    bg="#A94442",
    fg="white",
    relief="flat",
    command=root.destroy
).pack(
    side="bottom",
    fill="x",
    padx=10,
    pady=15
)


# Load optional demonstration data
if "--demo" in sys.argv:
    demo_data.loadDemoData(
        system,
        scheduledJobs,
        jobModule
    )

# Start application
showDashboard()
root.after_idle(updateContentSize)
root.mainloop()