"""
Utility functions for payroll management system.

This module contains helper functions for payroll calculations,
PDF payslip generation, notifications, and other business logic
that is shared across different apps.
"""

from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, date
from typing import Dict, List, Optional, Tuple
import calendar
import os
from io import BytesIO

# PDF generation imports (these would need to be installed)
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string


class PayrollCalculator:
    """
    Payroll calculation engine with support for various salary components.
    
    Handles calculation of gross salary, deductions, net salary,
    overtime pay, bonuses, and tax calculations.
    """
    
    def __init__(self, employee, payroll_rules=None):
        """
        Initialize calculator with employee and payroll rules.
        
        Args:
            employee: Employee instance
            payroll_rules: PayrollRules instance for the employee's department
        """
        self.employee = employee
        self.payroll_rules = payroll_rules
    
    def calculate_base_salary(self, days_worked: int = None, total_days: int = None) -> Decimal:
        """
        Calculate base salary based on days worked.
        
        Args:
            days_worked: Number of days worked in the month
            total_days: Total working days in the month
            
        Returns:
            Calculated base salary
        """
        base_salary = self.employee.base_salary
        
        if days_worked is not None and total_days is not None:
            # Pro-rated salary based on days worked
            if total_days > 0:
                daily_rate = base_salary / Decimal(str(total_days))
                return (daily_rate * Decimal(str(days_worked))).quantize(
                    Decimal('0.01'), rounding=ROUND_HALF_UP
                )
        
        return base_salary
    
    def calculate_overtime_pay(self, overtime_hours: Decimal, hourly_rate: Decimal = None) -> Decimal:
        """
        Calculate overtime pay based on hours and rate.
        
        Args:
            overtime_hours: Number of overtime hours worked
            hourly_rate: Base hourly rate (calculated from monthly salary if not provided)
            
        Returns:
            Overtime payment amount
        """
        if overtime_hours <= 0:
            return Decimal('0.00')
        
        if hourly_rate is None:
            # Calculate hourly rate from monthly salary (assuming 160 hours per month)
            monthly_hours = Decimal('160')
            hourly_rate = self.employee.base_salary / monthly_hours
        
        # Get overtime multiplier from payroll rules
        overtime_multiplier = Decimal('1.50')  # Default 1.5x
        if self.payroll_rules:
            overtime_multiplier = self.payroll_rules.overtime_rate
        
        overtime_pay = overtime_hours * hourly_rate * overtime_multiplier
        return overtime_pay.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    
    def calculate_performance_bonus(self, performance_rating: Decimal = None) -> Decimal:
        """
        Calculate performance bonus based on rating and rules.
        
        Args:
            performance_rating: Performance rating (0-100)
            
        Returns:
            Performance bonus amount
        """
        if not self.payroll_rules or not performance_rating:
            return Decimal('0.00')
        
        bonus_percentage = self.payroll_rules.performance_bonus_percentage
        if bonus_percentage <= 0:
            return Decimal('0.00')
        
        # Calculate bonus based on performance rating and base salary
        base_bonus = self.employee.base_salary * (bonus_percentage / Decimal('100'))
        performance_multiplier = performance_rating / Decimal('100')
        
        return (base_bonus * performance_multiplier).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_UP
        )
    
    def calculate_absence_deduction(self, absent_days: int, total_working_days: int) -> Decimal:
        """
        Calculate deduction for absent days.
        
        Args:
            absent_days: Number of days absent
            total_working_days: Total working days in the month
            
        Returns:
            Deduction amount for absences
        """
        if absent_days <= 0 or total_working_days <= 0:
            return Decimal('0.00')
        
        daily_salary = self.employee.base_salary / Decimal(str(total_working_days))
        absence_deduction = daily_salary * Decimal(str(absent_days))
        
        # Apply penalty percentage if defined in rules
        if self.payroll_rules and self.payroll_rules.absence_penalty_percentage > 0:
            penalty_multiplier = Decimal('1') + (
                self.payroll_rules.absence_penalty_percentage / Decimal('100')
            )
            absence_deduction *= penalty_multiplier
        
        return absence_deduction.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    
    def calculate_tax_deductions(self, gross_salary: Decimal) -> Dict[str, Decimal]:
        """
        Calculate tax deductions (simplified calculation).
        
        Args:
            gross_salary: Gross salary amount
            
        Returns:
            Dictionary with tax breakdown
        """
        # Simplified tax calculation - replace with actual tax rules
        federal_tax_rate = Decimal('0.15')  # 15%
        state_tax_rate = Decimal('0.05')    # 5%
        social_security_rate = Decimal('0.062')  # 6.2%
        medicare_rate = Decimal('0.0145')   # 1.45%
        
        federal_tax = (gross_salary * federal_tax_rate).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_UP
        )
        state_tax = (gross_salary * state_tax_rate).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_UP
        )
        social_security = (gross_salary * social_security_rate).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_UP
        )
        medicare = (gross_salary * medicare_rate).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_UP
        )
        
        return {
            'federal_tax': federal_tax,
            'state_tax': state_tax,
            'social_security': social_security,
            'medicare': medicare,
            'total_tax': federal_tax + state_tax + social_security + medicare
        }
    
    def calculate_complete_payroll(self, **kwargs) -> Dict[str, Decimal]:
        """
        Calculate complete payroll with all components.
        
        Args:
            **kwargs: Various payroll parameters
            
        Returns:
            Complete payroll calculation breakdown
        """
        # Extract parameters
        days_worked = kwargs.get('days_worked')
        total_days = kwargs.get('total_days')
        overtime_hours = kwargs.get('overtime_hours', Decimal('0.00'))
        performance_rating = kwargs.get('performance_rating')
        absent_days = kwargs.get('absent_days', 0)
        additional_bonuses = kwargs.get('additional_bonuses', Decimal('0.00'))
        additional_deductions = kwargs.get('additional_deductions', Decimal('0.00'))
        
        # Calculate base salary
        base_salary = self.calculate_base_salary(days_worked, total_days)
        
        # Calculate overtime pay
        overtime_pay = self.calculate_overtime_pay(overtime_hours)
        
        # Calculate performance bonus
        performance_bonus = self.calculate_performance_bonus(performance_rating)
        
        # Calculate absence deduction
        absence_deduction = self.calculate_absence_deduction(
            absent_days, total_days or 22  # Default 22 working days
        )
        
        # Calculate gross salary
        gross_salary = (
            base_salary + overtime_pay + performance_bonus + additional_bonuses
        )
        
        # Calculate tax deductions
        tax_breakdown = self.calculate_tax_deductions(gross_salary)
        
        # Calculate total deductions
        total_deductions = (
            tax_breakdown['total_tax'] + absence_deduction + additional_deductions
        )
        
        # Calculate net salary
        net_salary = gross_salary - total_deductions
        
        return {
            'base_salary': base_salary,
            'overtime_pay': overtime_pay,
            'performance_bonus': performance_bonus,
            'additional_bonuses': additional_bonuses,
            'gross_salary': gross_salary,
            'federal_tax': tax_breakdown['federal_tax'],
            'state_tax': tax_breakdown['state_tax'],
            'social_security': tax_breakdown['social_security'],
            'medicare': tax_breakdown['medicare'],
            'absence_deduction': absence_deduction,
            'additional_deductions': additional_deductions,
            'total_deductions': total_deductions,
            'net_salary': net_salary
        }


class PayslipGenerator:
    """
    PDF payslip generator using ReportLab.
    
    Creates professional payslips with company branding,
    employee details, and detailed salary breakdown.
    """
    
    def __init__(self, company, employee, payroll_data):
        """
        Initialize payslip generator.
        
        Args:
            company: Company instance
            employee: Employee instance
            payroll_data: Dictionary with payroll calculation results
        """
        self.company = company
        self.employee = employee
        self.payroll_data = payroll_data
    
    def generate_payslip_pdf(self, month: int, year: int) -> bytes:
        """
        Generate PDF payslip.
        
        Args:
            month: Payroll month
            year: Payroll year
            
        Returns:
            PDF bytes
        """
        if not REPORTLAB_AVAILABLE:
            raise ImportError("ReportLab is required for PDF generation")
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        # Add company header
        story.append(Paragraph(f"<b>{self.company.name}</b>", title_style))
        story.append(Paragraph(self.company.address, styles['Normal']))
        story.append(Paragraph(f"Phone: {self.company.phone} | Email: {self.company.email}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Add payslip title
        month_name = calendar.month_name[month]
        story.append(Paragraph(f"<b>PAYSLIP - {month_name} {year}</b>", title_style))
        story.append(Spacer(1, 20))
        
        # Employee information table
        employee_data = [
            ['Employee ID:', self.employee.employee_id],
            ['Name:', self.employee.full_name],
            ['Department:', self.employee.get_department_display()],
            ['Position:', self.employee.position],
        ]
        
        employee_table = Table(employee_data, colWidths=[2*inch, 3*inch])
        employee_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        story.append(employee_table)
        story.append(Spacer(1, 20))
        
        # Salary breakdown table
        salary_data = [
            ['Description', 'Amount'],
            ['Base Salary', f"${self.payroll_data['base_salary']:,.2f}"],
            ['Overtime Pay', f"${self.payroll_data['overtime_pay']:,.2f}"],
            ['Performance Bonus', f"${self.payroll_data['performance_bonus']:,.2f}"],
            ['Additional Bonuses', f"${self.payroll_data['additional_bonuses']:,.2f}"],
            ['', ''],
            ['Gross Salary', f"${self.payroll_data['gross_salary']:,.2f}"],
            ['', ''],
            ['Deductions:', ''],
            ['Federal Tax', f"${self.payroll_data['federal_tax']:,.2f}"],
            ['State Tax', f"${self.payroll_data['state_tax']:,.2f}"],
            ['Social Security', f"${self.payroll_data['social_security']:,.2f}"],
            ['Medicare', f"${self.payroll_data['medicare']:,.2f}"],
            ['Absence Deduction', f"${self.payroll_data['absence_deduction']:,.2f}"],
            ['Additional Deductions', f"${self.payroll_data['additional_deductions']:,.2f}"],
            ['', ''],
            ['Total Deductions', f"${self.payroll_data['total_deductions']:,.2f}"],
            ['', ''],
            ['Net Salary', f"${self.payroll_data['net_salary']:,.2f}"],
        ]
        
        salary_table = Table(salary_data, colWidths=[3*inch, 2*inch])
        salary_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 6), (-1, 6), 'Helvetica-Bold'),
            ('FONTNAME', (0, 16), (-1, 16), 'Helvetica-Bold'),
            ('FONTNAME', (0, 18), (-1, 18), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 18), (-1, 18), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('BACKGROUND', (0, 6), (-1, 6), colors.lightgrey),
            ('BACKGROUND', (0, 16), (-1, 16), colors.lightgrey),
            ('BACKGROUND', (0, 18), (-1, 18), colors.lightblue),
        ]))
        
        story.append(salary_table)
        story.append(Spacer(1, 30))
        
        # Footer
        story.append(Paragraph("This is a computer-generated payslip.", styles['Normal']))
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()


class NotificationManager:
    """
    Manager for sending notifications to users.
    
    Handles email notifications for payroll events,
    approvals, rejections, and other important updates.
    """
    
    @staticmethod
    def send_payroll_submission_notification(submission, director_emails: List[str]):
        """
        Notify directors about new payroll submission.
        
        Args:
            submission: PayrollSubmission instance
            director_emails: List of director email addresses
        """
        subject = f"New Payroll Submission - {submission.get_department_display()} ({submission.month}/{submission.year})"
        
        context = {
            'submission': submission,
            'total_amount': f"${submission.total_amount:,.2f}",
            'payroll_count': submission.payrolls.count(),
        }
        
        message = render_to_string('emails/payroll_submission.txt', context)
        html_message = render_to_string('emails/payroll_submission.html', context)
        
        send_mail(
            subject=subject,
            message=message,
            html_message=html_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=director_emails,
            fail_silently=False,
        )
    
    @staticmethod
    def send_payroll_approval_notification(submission, hr_emails: List[str]):
        """
        Notify HR about payroll approval.
        
        Args:
            submission: PayrollSubmission instance
            hr_emails: List of HR email addresses
        """
        subject = f"Payroll Approved - {submission.get_department_display()} ({submission.month}/{submission.year})"
        
        context = {
            'submission': submission,
            'total_amount': f"${submission.total_amount:,.2f}",
        }
        
        message = render_to_string('emails/payroll_approved.txt', context)
        html_message = render_to_string('emails/payroll_approved.html', context)
        
        send_mail(
            subject=subject,
            message=message,
            html_message=html_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=hr_emails,
            fail_silently=False,
        )
    
    @staticmethod
    def send_payroll_rejection_notification(submission, hr_emails: List[str], reason: str):
        """
        Notify HR about payroll rejection.
        
        Args:
            submission: PayrollSubmission instance
            hr_emails: List of HR email addresses
            reason: Rejection reason
        """
        subject = f"Payroll Rejected - {submission.get_department_display()} ({submission.month}/{submission.year})"
        
        context = {
            'submission': submission,
            'reason': reason,
        }
        
        message = render_to_string('emails/payroll_rejected.txt', context)
        html_message = render_to_string('emails/payroll_rejected.html', context)
        
        send_mail(
            subject=subject,
            message=message,
            html_message=html_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=hr_emails,
            fail_silently=False,
        )


def get_working_days_in_month(year: int, month: int) -> int:
    """
    Calculate working days in a month (excluding weekends).
    
    Args:
        year: Year
        month: Month
        
    Returns:
        Number of working days
    """
    # Get the number of days in the month
    days_in_month = calendar.monthrange(year, month)[1]
    working_days = 0
    
    for day in range(1, days_in_month + 1):
        weekday = date(year, month, day).weekday()
        # Monday = 0, Sunday = 6
        if weekday < 5:  # Monday to Friday
            working_days += 1
    
    return working_days


def generate_submission_id(department: str, month: int, year: int) -> str:
    """
    Generate unique submission ID for payroll batches.
    
    Args:
        department: Department name
        month: Month
        year: Year
        
    Returns:
        Unique submission ID
    """
    dept_code = department.upper()[:3]
    return f"SUB-{dept_code}-{year}{month:02d}-{datetime.now().strftime('%H%M%S')}"


def validate_payroll_period(month: int, year: int) -> Tuple[bool, str]:
    """
    Validate payroll period is valid and not in future.
    
    Args:
        month: Month (1-12)
        year: Year
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not 1 <= month <= 12:
        return False, "Month must be between 1 and 12"
    
    if year < 2020 or year > 2030:
        return False, "Year must be between 2020 and 2030"
    
    current_date = date.today()
    payroll_date = date(year, month, 1)
    
    if payroll_date > current_date:
        return False, "Cannot create payroll for future months"
    
    return True, ""


def calculate_department_payroll_total(payrolls) -> Dict[str, Decimal]:
    """
    Calculate total payroll amounts for a department.
    
    Args:
        payrolls: QuerySet of Payroll objects
        
    Returns:
        Dictionary with payroll totals
    """
    total_gross = Decimal('0.00')
    total_deductions = Decimal('0.00')
    total_net = Decimal('0.00')
    
    for payroll in payrolls:
        total_gross += payroll.gross_salary
        total_deductions += payroll.deductions
        total_net += payroll.net_salary
    
    return {
        'total_gross': total_gross,
        'total_deductions': total_deductions,
        'total_net': total_net,
        'employee_count': len(payrolls)
    }