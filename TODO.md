# HR Dashboard Debug and Implementation TODO

## Current Issues
- Employees table not displaying data (likely empty DB or API issues)
- Payroll sections (rules, preparation, history, payslips, analytics) not implemented
- API response formats inconsistent between apps

## Tasks to Complete

### 1. Backend API Fixes
- [ ] Update payroll/views.py EmployeeView to return consistent response format
- [ ] Add PayrollRulesView for payroll rules management
- [ ] Add PayrollSubmissionView for payroll history
- [ ] Update payroll/urls.py with new endpoints

### 2. Frontend JavaScript Implementation
- [ ] Implement loadPayrollRules() function in main.js
- [ ] Implement loadPayrollData() for payroll preparation
- [ ] Implement loadPayrollHistory() for payroll submissions
- [ ] Implement loadPayslips() for payslip management
- [ ] Implement loadAnalytics() for department analytics
- [ ] Update loadEmployees() to handle response format properly

### 3. Frontend HTML Updates
- [ ] Update dashboard_hr.html script section to call new functions
- [ ] Implement submitPayroll() and generatePayslips() functions
- [ ] Add proper error handling and loading states

### 4. Database Seeding
- [ ] Create seed_data management command
- [ ] Add sample employees and payroll data
- [ ] Run migrations and seed data

### 5. Testing and Validation
- [ ] Test employee loading and display
- [ ] Test payroll rules loading/saving
- [ ] Test payroll preparation workflow
- [ ] Test payroll history display
- [ ] Test payslips functionality
- [ ] Test analytics display

## Progress Tracking
- Started: [Date/Time]
- Last Updated: [Date/Time]
- Status: In Progress
