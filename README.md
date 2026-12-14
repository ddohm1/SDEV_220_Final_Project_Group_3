## Overview
### SDEV_220_Final_Project_Group_3
Final Project for SDEV220 making a system for a painting company.
### The purpose of the system
Many family-run or small, independent painting companies rely on a wide variety of tools and systems to keep their business running.This can quickly get very disorganized. Our goal with our system is to make a one-stop shop. A singular place where our clients can go to manage customer information, manage estimates, schedule jobs, track materials, generate invoices, and produce reports. We’ll be doing this for one business but it could be repurposed for any small painting contractor.

### How to run the program

There are two ways to run the program.
1. The default way is just to download this repository, use your favorite virtual environment for python, and in the terminal type in "python gui.py". This will automatically launch the user interface.
2. The other way is to download this repository, use your favorite virtual environment for python, and in the terminal type in "python gui.py --demo". This will also automatically launch the user interface but this time with some generic data already pre-loaded in so you can test it.

### How to run unit tests
* Download this repository
* Use your favorite virtual environment for python
* In the terminal type in:
```
python -m unittest discover -v
```
* Expected result: 88 tests passed.

### What you can do in the program
* Dashboard
    * Inside the interface you will immediately see a Dashboard. This is a great spot to see an overview of how everything is running.
* Customer Management
    * In the next tab, you can add/update customer information, search for customers, and see a list of customers.
* Estimate Management 
    * Next, you can choose which customer you would like to make an estimate for.
    * Then you can either register a new employee or assign an already employed employee to the job. You can also see the list of staff members assigned to this potential job. 
    * Next, you can add/remove your materials for the project. Once you put in the total estimated hours for the job, you create an estimate.
* Job Scheduling 
    * In this tab, you can enter the information of future jobs and see currently scheduled projects
* Materials Tracking
    * You can add materials, see current inventory, and record material usage. 
* Invoice Generation
    * In this tab you can select a customer, calculate sales tax, generate an invoice and see a list of previous invoices and their current payment status.
    * You can also update their payment status and view the invoice.
* Generate Reports
    * Completed Jobs- This shows a list of completed jobs. You can "refresh report" to update this page.
    * Upcoming Jobs- This shows a report of the projects scheduled to start after today's date. (Does not include jobs starting today because those are in-progress)
    * Monthly Revenue- This shows monthly billed revenue, sales tax, and invoice payment statistics.
    * Project Profitability- This compares the billed revenue with estimated labor and material costs.
* Exit
    * Closes the program. (Note: Does not currently save data to any files.)

## Included Files In This Repository

### #Implement Job Scheduling.py
A python program that contains the base classes for PaintingJob and Material and goes through potential ways to make and display a job, track materials, and monitor current inventory levels.

### abc_painting_contractors_system.py
A text-based system that our GUI runs off of that contains Customer Management, Invoice Generation, and Estimate Management. 

### ABCPAINTING
A file made to test the fork/pull feature on GitHub.

### demo_data.py
This contains optional demonstration data used within the main GUI

### git1116.png
A screenshot showing a successful usage of GitHub's collaboration features.

### Group_3_Final_Project_Launch.docx
A document containing our original project proposal

### gui.py
The main GUI interface utilizes tkinter. It has the following main tabs:
* Dashboard
* Customer Management
* Estimate Management
* Job Scheduling
* Materials Tracking
* Invoice Generation
* Generate Reports

### README_Anna.md
A file made to test the fork/pull feature on GitHub.

### README.md
This is what you're currently reading!

### Report of results with sample output.docx
Documentation containing results with sample output for each of the different tabs in the user interface.

### reports.py
Generates reports for for things like Job Status, Completed Jobs, Upcoming Jobs, In progress Jobs, Monthly Revenue, and Project Profitability.

### test_invoice.py 
Unit Tests for Invoice Generation

### test_job_history.py
Unit Tests for storing job history.

### test_reports.py
Unit Tests for Job, Revenue, and Profitability Reports

### UML class diagrams.drawio(with job history).drawio
A copy of the UML class diagram but in its draw.io formatting

### UML class diagrams.drawio(with job history).drawio.png
A copy of the UML class diagram but saved as a PNG

## Made by
* Dianna Dohm

* Anna Ovcherenko

* Abisola Sanni

* Cecilia Wahlen