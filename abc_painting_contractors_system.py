#imports
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import date

#Material Class definition
class Material:
    def __init__(self, name, quantity, cost):
        self.name = name
        self.quantity = quantity
        self.cost = cost

    def use_material(self, amount):
        if 0 < amount <= self.quantity:
            self.quantity -= amount
            print(f"{amount} units of {self.name} used.")
        else:
            print("Invalid amount or insufficient inventory.")

    def display_inventory(self):
        print(f"{self.name}: {self.quantity} units available")

#optional edited Painting Job Class definition (makes painters a list of employee objects and adds in customer ID)
class PaintingJob:
    def __init__(self, job_id, project_name, painterList, start_date, completion_date, customerID= None):
        self.job_id = job_id
        self.customerID = customerID
        self.project_name = project_name
        self.painterList = list(painterList)
        self.start_date = start_date
        self.completion_date = completion_date

    def display_job(self):
        print(f"\nJob ID: {self.job_id}")
        print(f"Customer ID: {self.customerID}")
        print(f"Project: {self.project_name}")
        for painter in self.painterList:
            print(f"Painter: {painter.firstName} {painter.lastName}")
        print(f"Start Date: {self.start_date}")
        print(f"Completion Date: {self.completion_date}")


#Customer Class definition
class Customer():
    def __init__(self, customerID, firstName, lastName, phoneNum, email, address):
        self.customerID = customerID
        self.firstName = firstName
        self.lastName = lastName
        self.phoneNum = phoneNum
        self.email = email
        self.address = address
        self.jobList = []

    def addJob(self, job):
        if job not in self.jobList:
            job.customerID = self.customerID
            self.jobList.append(job)

    def displayJobHistory(self):
        if not self.jobList:
            print("No job history found.")
        else:
            for job in self.jobList:
                job.display_job()


# Invoice Class definition
class Invoice:
    def __init__(self, invoiceID, customerID, subtotal, taxRate):
        self.invoiceID = invoiceID
        self.customerID = customerID
        self.invoiceDate = date.today().isoformat()
        self.subtotal = subtotal
        self.taxRate = taxRate
        self.salesTax = calculateSalesTax(subtotal, taxRate)
        self.total = subtotal + self.salesTax
        self.paymentStatus = "Unpaid"

#employee class definition
class Employee():
    def __init__(self, employeeID, firstName, lastName, phoneNum, position, payRate):
            self.employeeID = employeeID
            self.firstName = firstName
            self.lastName = lastName
            self.phoneNum = phoneNum
            self.position = position
            self.payRate = payRate

#Estimate Class definition
class Estimate():
    def __init__(self, estimateID, customerID, employeeList, numHours, materialList, taxRate):
        self.estimateID = estimateID
        self.customerID = customerID
        self.estimateDate = date.today().isoformat()
        self.laborCost = calculateLaborCosts(employeeList, numHours)
        self.materialCost = calculateMaterialCosts(materialList)
        subtotal = self.laborCost + self.materialCost
        self.salesTax = calculateSalesTax(subtotal, taxRate)
        self.totalCost = subtotal + self.salesTax

#calculate labor costs
def calculateLaborCosts(employeeList, numHours):
    laborCost = Decimal("0.00")
    numHours = Decimal(str(numHours))

    for employee in employeeList:
        laborCost += employee.payRate *numHours
    return laborCost

#choose employees for job
def getEmployeeList(employeeList):
    jobEmployeeList = []
    for employee in employeeList:
        choice = input(f"Should {employee.firstName} {employee.lastName} be on this job? ")
        choice = choice.upper()
        if choice == "YES":
            jobEmployeeList.append(employee)
    return jobEmployeeList

#calculate material costs
def calculateMaterialCosts(materialList):
    materialCost = Decimal("0.0")
    for material in materialList:
        materialCost += Decimal(str(material.cost)) * Decimal(str(material.quantity))
    return materialCost

#Main menu options
def mainMenu():
    print("Please choose an option from the following menu:")
    print("0. Customer Managemnet Menu")
    print("1. Estimate Management Menu")
    print("2. Job Scheduling Menu")
    print("3. Materials Tracking Menu")
    print("4. Invoice Generation Menu")
    print("5. Generate Reports Menu")
    print("6. Employee Management Menu")#added this so the employees are already in there when you go to schedule a job
    print("999. Quit")
    while True:
        try:
            mainMenuChoice = int(input("Which option would you like? "))
            return mainMenuChoice
        except ValueError:
            print("Error: Please enter a valid number.")

#Customer managemnet options
def customerManagementMenu():
    print("Please choose an option from the following menu.")
    print("0. Add new customer.")
    print("1. Search for existing customers.")
    print("2. Update customer information.")
    print("999. Quit menu.")

    while True:
        try:
            customerChoice = int(input("Which option would you like? "))
            return customerChoice
        except ValueError:
            print("Error: Please enter a valid number.")

#Estimate management options
def estimateManagementMenu():
    print("Please choose an option from the following menu.")
    print("0. Create painting estimates")
    print("1. Calculate labor costs")
    print("2. Calculate material costs")
    print("3. Calculate total project costs")
    print("999. Quit menu")

    while True:
        try:
            estimateChoice = int(input("Which option would you like? "))
            return estimateChoice
        except ValueError:
            print("Error: Please enter a valid number.")

#employee management menu
def employeeManagementMenu():
    print("Please choose an option from the following menu.")
    print("0. Add new employee.")
    print("1. Search for existing employees.")
    print("2. Update employee information.")
    print("999. Quit menu.")

    while True:
        try:
            employeeChoice = int(input("Which option would you like? "))
            return employeeChoice
        except ValueError:
            print("Error: Please enter a valid number.")

#add new customers function
def addNewCustomer(customerCount):
    firstNameInput = input("What is the customer's first name? ")
    lastNameInput = input("What is the customer's last name? ")
    phoneNumInput = input("What is the customer's phone number?")
    emailInput = input("What is the customer's email address? ")
    addressInput = input("What is the customer's address? ")
    customerIDInput = customerCount

    newCustomer = Customer(customerIDInput, firstNameInput, lastNameInput, phoneNumInput, emailInput, addressInput)
    customerList.append(newCustomer)

#search for customer
def searchForCustomer(firstNameInput, lastNameInput, customerList):
    for customer in customerList:
        if customer.firstName.lower() == firstNameInput.lower() and customer.lastName.lower() == lastNameInput.lower():
            print("Found ", customer.firstName, " ", customer.lastName, "!")
            print("Here is the current customer information:")
            print("Customer ID: ", customer.customerID)
            print("First Name: ", customer.firstName)
            print("Last Name: ", customer.lastName)
            print("Phone Number: ", customer.phoneNum)
            print("Email Address: ", customer.email)
            print("Address: ", customer.address)
            print("\nJob History:")
            customer.displayJobHistory()
            return customer
    print("Not found!")
    blankCustomer = Customer(0, "", "", "", "","",)
    return blankCustomer

#update customer information
def updateCustomerInfo(updateCustomer):
    print("Here is the current customer information:")
    print("First Name: ", updateCustomer.firstName)
    print("Last Name: ", updateCustomer.lastName)
    print("Phone Number: ", updateCustomer.phoneNum)
    print("Email Addresss: ", updateCustomer.email)
    print("Address: ", updateCustomer.address)
    while True:
        print("\nPlease choose an option from the following menu to update.")
        print("0. First Name")
        print("1. Last Name")
        print("2. Phone Number")
        print("3. Email Address")
        print("4. Address")
        print("999. Quit menu")

        while True:
            try:
                updateChoice = int(input("Which option would you like? "))
                break
            except ValueError:
                print("Error: Please enter a valid number.")

        match updateChoice:
            case 0:#update first name
                firstNameInput = input("What is the customer's first name? ")
                updateCustomer.firstName = firstNameInput
            case 1: #update last name
                lastNameInput = input("What is the customer's last name? ")
                updateCustomer.lastName = lastNameInput
            case 2: #update phone number
                phoneNumInput = input("What is the customer's phone number?")
                updateCustomer.phoneNum = phoneNumInput
            case 3: #update email address
                emailInput = input("What is the customer's email address? ")
                updateCustomer.email = emailInput
            case 4: #update adress
                addressInput = input("What is the customer's address? ")
                updateCustomer.address = addressInput
            case 999: #quit
                break
            case _: #oops
                print("Error")
        if updateChoice != 999:
            print("Here is the current customer information:")
            print("First Name: ", updateCustomer.firstName)
            print("Last Name: ", updateCustomer.lastName)
            print("Phone Number: ", updateCustomer.phoneNum)
            print("Email Addresss: ", updateCustomer.email)
            print("Address: ", updateCustomer.address)
    


#add new employee function
def addNewEmployee(employeeCount):
    firstNameInput = input("What is the employee's first name? ")
    lastNameInput = input("What is the employee's last name? ")
    phoneNumInput = input("What is the employee's phone number?")
    positionInput = input("What is the employee's position?")
    while True:
        try:
            payRateInput = Decimal(input("What is the employee's pay rate? $"))
            if not payRateInput.is_finite() or payRateInput < 0:
                print("Error: Please enter a valid pay rate.")
                continue
            break
        except InvalidOperation:
            print("Error: Please enter a valid number.")
    employeeIDCount = employeeCount

    newEmployee = Employee(employeeIDCount, firstNameInput, lastNameInput, phoneNumInput, positionInput, payRateInput)
    employeeList.append(newEmployee)


# Calculate sales tax
def calculateSalesTax(subtotal, taxRate):
    subtotal = Decimal(str(subtotal))
    taxRate = Decimal(str(taxRate))

    if not subtotal.is_finite() or not taxRate.is_finite():
        raise ValueError("Invalid amount.")

    if subtotal < 0:
        raise ValueError("Project cost cannot be negative.")

    if not 0 <= taxRate <= 100:
        raise ValueError("Invalid sales tax rate.")

    salesTax = subtotal * taxRate / Decimal("100")

    return salesTax.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


# Generate customer invoices
def generateCustomerInvoice(customerID, subtotal, taxRate):
    customer = None

    for existingCustomer in customerList:
        if existingCustomer.customerID == customerID:
            customer = existingCustomer
            break

    if customer is None:
        raise ValueError("Customer not found.")

    subtotal = Decimal(str(subtotal))
    taxRate = Decimal(str(taxRate))

    calculateSalesTax(subtotal, taxRate)

    subtotal = subtotal.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

    invoiceID = 2000 + len(invoiceList)

    newInvoice = Invoice(
        invoiceID,
        customerID,
        subtotal,
        taxRate
    )

    invoiceList.append(newInvoice)

    return newInvoice



# Display customer invoice
def displayInvoice(invoice):
    customer = next(
        (c for c in customerList
         if c.customerID == invoice.customerID),
        None
    )

    if customer is None:
        raise ValueError("Customer not found.")

    invoiceText = (
        "ABC PAINTING CONTRACTORS\n"
        "CUSTOMER INVOICE\n"
        "--------------------------------\n"
        f"Invoice ID: {invoice.invoiceID}\n"
        f"Date: {invoice.invoiceDate}\n"
        f"Customer ID: {customer.customerID}\n"
        f"Customer: {customer.firstName} "
        f"{customer.lastName}\n"
        f"Phone: {customer.phoneNum}\n"
        f"Email: {customer.email}\n"
        f"Address: {customer.address}\n"
        "--------------------------------\n"
        f"Subtotal: ${invoice.subtotal:.2f}\n"
        f"Tax Rate: {invoice.taxRate}%\n"
        f"Sales Tax: ${invoice.salesTax:.2f}\n"
        f"Total: ${invoice.total:.2f}\n"
        f"Payment Status: {invoice.paymentStatus}\n"
        "--------------------------------"
    )

    return invoiceText



# Record payment status
def recordPaymentStatus(invoiceID, paymentStatus):
    validStatuses = (
        "Unpaid",
        "Paid",
        "Partially Paid"
    )

    if paymentStatus not in validStatuses:
        raise ValueError("Invalid payment status.")

    for invoice in invoiceList:
        if invoice.invoiceID == invoiceID:
            invoice.paymentStatus = paymentStatus
            return invoice

    raise ValueError("Invoice not found.")



# Invoice generation menu
def invoiceGenerationMenu():
    print("\nInvoice Generation Menu")
    print("0. Generate customer invoice")
    print("1. Calculate sales tax")
    print("2. Record payment status")
    print("3. View all invoices")
    print("999. Return to main menu")

    return input("Which option would you like? ")



# Handle invoice generation menu
def manageInvoices():
    while True:
        invoiceChoice = invoiceGenerationMenu()

        try:
            match invoiceChoice:

                case "0":#generate customer invoice
                    customerID = int(input(
                        "Enter customer ID: "
                    ))

                    subtotal = Decimal(input(
                        "Enter project cost: $"
                    ))

                    taxRate = Decimal(input(
                        "Enter sales tax rate (%): "
                    ))

                    invoice = generateCustomerInvoice(
                        customerID,
                        subtotal,
                        taxRate
                    )

                    print("\n" + displayInvoice(invoice))

                case "1": #calculate sales tax
                    subtotal = Decimal(input(
                        "Enter project cost: $"
                    ))

                    taxRate = Decimal(input(
                        "Enter sales tax rate (%): "
                    ))

                    calculateSalesTax(subtotal, taxRate)

                    subtotal = subtotal.quantize(
                        Decimal("0.01"),
                        rounding=ROUND_HALF_UP
                    )

                    salesTax = calculateSalesTax(
                        subtotal,
                        taxRate
                    )

                    print(f"Sales Tax: ${salesTax:.2f}")
                    print(f"Total: ${subtotal + salesTax:.2f}")

                case "2": #record payment status
                    invoiceID = int(input(
                        "Enter invoice ID: "
                    ))

                    print("0. Unpaid")
                    print("1. Paid")
                    print("2. Partially Paid")

                    statusOptions = {
                        "0": "Unpaid",
                        "1": "Paid",
                        "2": "Partially Paid"
                    }

                    statusChoice = input(
                        "Select payment status: "
                    )

                    if statusChoice not in statusOptions:
                        raise ValueError("Invalid option.")

                    invoice = recordPaymentStatus(
                        invoiceID,
                        statusOptions[statusChoice]
                    )

                    print("Payment status updated.")
                    print(f"Status: {invoice.paymentStatus}")

                case "3": #view all invoices
                    if not invoiceList:
                        print("No invoices found.")

                    for invoice in invoiceList:
                        print("\n" + displayInvoice(invoice))

                case "999":
                    return

                case _:
                    print("Invalid option.")

        except (ValueError, InvalidOperation) as error:
            print(f"Error: {error}")



#main program loop
customerCount = 1000 #used for customerID
employeeCount = 1000 #used for employeeID
estimateCount = 1000
customerList = [] #holds customers
invoiceList = [] #holds invoices
employeeList = [] #holds employees
materialList = []
estimateList = []

if __name__ == "__main__":
    while True:
        choice = mainMenu()
        match choice:
            case 0:#customer management menu
                customerChoice = customerManagementMenu()
                match customerChoice:
                    case 0: #Add new customer
                        addNewCustomer(customerCount)
                        customerCount += 1
                    case 1: # Search for existing customers.
                        firstNameInput = input("What is the first name of the cutomer you are looking for? ")
                        lastNameInput = input("What is the last name of the cutomer you are looking for? ")
                        searchCustomer = searchForCustomer(firstNameInput, lastNameInput, customerList)
                    case 2: #Update customer information.
                        firstNameUpdateInput = input("What is the first name of the cutomer you are looking for? ")
                        lastNameUpdateInput = input("What is the last name of the cutomer you are looking for? ")
                        updateCustomer = searchForCustomer(firstNameUpdateInput, lastNameUpdateInput, customerList)
                        if updateCustomer.customerID == 0:
                            print("Error: Customer doesn't exist.")
                            continue
                        updateCustomerInfo(updateCustomer)
                    case 999:
                        continue
                    case _:
                        print("Error")
            case 1: #estimate management menu
                estimateChoice = estimateManagementMenu()
                match estimateChoice:
                    case 0: #Create painting estimates
                        print("Which customer is this estimate for?")
                        for customer in customerList:
                            print(customer.customerID, ". ", customer.firstName, " ", customer.lastName)
                        
                        while True:
                            try:
                                customerIDInput = int(input("Which customer ID is the estimate for"))
                                break
                            except ValueError:
                                print("Error: Please enter a valid number.")
                        jobEmployeeList = getEmployeeList(employeeList)
                        if not jobEmployeeList:
                            print("Error: No employee selected.")
                            continue
                        while True:
                            try:
                                totalHours = int(input("How many total hours are estimated for this project amongst all employees? "))
                                if totalHours <= 0:
                                    print("Error: Hours must be positive.")
                                    continue
                                break
                            except ValueError:
                                print("Error: Please enter a valid number.")

                        numHours = Decimal(totalHours) / Decimal(len(jobEmployeeList))
                        while True:
                            try:
                                taxRateInput = Decimal(input("What is the tax rate for this job? "))
                                if not taxRateInput.is_finite() or not 0 <= taxRateInput <= 100:
                                    print("Error: Please enter a valid tax rate.")
                                    continue
                                break
                            except InvalidOperation:
                                print("Error: Please enter a valid number.")

                        newEstimate = Estimate(estimateCount, customerIDInput,jobEmployeeList, numHours, materialList, taxRateInput)
                        estimateList.append(newEstimate)
                        estimateCount += 1

                        print("Here is your Estimate:")
                        print("Estimate ID: ", newEstimate.estimateID)
                        print("Customer ID: ", newEstimate.customerID)
                        print("Estimate Date: ", newEstimate.estimateDate)
                        print(f"Labor Cost: ${newEstimate.laborCost:.2f}")
                        print(f"Material Cost: ${newEstimate.materialCost:.2f}")
                        print(f"Sales Tax: ${newEstimate.salesTax:.2f}")
                        print(f"Total Cost: ${newEstimate.totalCost:.2f}")

                    case 1: #Calculate labor costs
                        jobEmployeeList = getEmployeeList(employeeList)
                        if not jobEmployeeList:
                            print("Error: No employee selected.")
                            continue
                        while True:
                            try:
                                totalHours = int(input("How many total hours are estimated for this project amongst all employees? "))
                                if totalHours <= 0:
                                    print("Error: Hours must be positive.")
                                    continue
                                break
                            except ValueError:
                                print("Error: Please enter a valid number.")

                        numHours = Decimal(totalHours) / Decimal(len(jobEmployeeList))
                        laborCost = calculateLaborCosts(jobEmployeeList, numHours)
                        print(f"Total labor cost: ${laborCost:.2f}")
                    case 2:#calculate material costs
                        materialCost = calculateMaterialCosts(materialList)
                        print(f"Total material cost: ${materialCost:.2f}")
                    case 3: #Calculate total project costs
                        print("Which customer is this estimate for?")
                        for customer in customerList:
                            print(customer.customerID, ". ", customer.firstName, " ", customer.lastName)
                        while True:
                            try:
                                customerIDInput = int(input("Which customer ID is the estimate for"))
                                break
                            except ValueError:
                                print("Error: Please enter a valid number.")
                        jobEmployeeList = getEmployeeList(employeeList)
                        if not jobEmployeeList:
                            print("Error: No employee selected.")
                            continue
                        while True:
                            try:
                                totalHours = int(input("How many total hours are estimated for this project amongst all employees? "))
                                if totalHours <= 0:
                                    print("Error: Hours must be positive.")
                                    continue
                                break
                            except ValueError:
                                print("Error: Please enter a valid number.")

                        numHours = Decimal(totalHours) / Decimal(len(jobEmployeeList))
                        while True:
                            try:
                                taxRateInput = Decimal(input("What is the tax rate for this job? "))

                                if not taxRateInput.is_finite() or not 0 <= taxRateInput <= 100:
                                    print("Error: Please enter a valid tax rate.")
                                    continue

                                break

                            except InvalidOperation:
                                print("Error: Please enter a valid number.")
                        newEstimate = Estimate(estimateCount, customerIDInput,jobEmployeeList, numHours, materialList, taxRateInput)
                        estimateList.append(newEstimate)
                        estimateCount += 1

                        print(f"Total cost of project is estimated to be: ${newEstimate.totalCost:.2f}")
                    case 999:
                        continue
                    case _:
                        print("Error")
            case 2: #job scheduling menu
                pass
            case 3:#Materials Tracking Menu
                pass 
            case 4:#Invoice Generation Menu
                manageInvoices()
            case 5: #Generate Reports Menu
                pass
            case 6: #Employee Management Menu
                employeChoice = employeeManagementMenu()
                match employeChoice:
                    case 0:#Add new employee
                        addNewEmployee(employeeCount)
                        employeeCount += 1
                    case 1: #search for existing employees
                        pass
                    case 2: #update employee information
                        pass
                    case 999:
                        continue
                    case _:
                        print("Error")
            case 999:
                break
            case _:
                print("Error")