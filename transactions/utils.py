"""
Utility functions for exporting transaction data to various formats.
This module provides functionality to export transaction data to Excel and PDF formats.
"""

from django.http import HttpResponse
from django.utils import timezone
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.units import inch
import io


def export_to_excel(queryset):
    """
    Export transaction queryset to Excel format using openpyxl.
    
    Args:
        queryset: QuerySet of Transaction objects to export
        
    Returns:
        HttpResponse: Excel file as HTTP response with appropriate headers
    """
    # Create a new workbook and select active worksheet
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Transactions Report"
    
    # Define header styling
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    
    # Define column headers
    headers = [
        'Transaction ID',
        'Transaction Type', 
        'Remark',
        'Amount',
        'Transaction Date',
        'Created Date'
    ]
    
    # Write headers to worksheet
    for col_num, header in enumerate(headers, 1):
        cell = worksheet.cell(row=1, column=col_num)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
    
    # Write transaction data to worksheet
    for row_num, transaction in enumerate(queryset, 2):
        worksheet.cell(row=row_num, column=1, value=transaction.id)
        worksheet.cell(row=row_num, column=2, value=transaction.get_transaction_type_display())
        worksheet.cell(row=row_num, column=3, value=transaction.remark)
        worksheet.cell(row=row_num, column=4, value=float(transaction.amount))
        worksheet.cell(row=row_num, column=5, value=transaction.timestamp.strftime('%Y-%m-%d %H:%M:%S'))
        worksheet.cell(row=row_num, column=6, value=transaction.created_at.strftime('%Y-%m-%d %H:%M:%S'))
    
    # Auto-adjust column widths
    for column in worksheet.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)  # Cap at 50 characters
        worksheet.column_dimensions[column_letter].width = adjusted_width
    
    # Create HTTP response with Excel file
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=transactions_report_{timezone.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    
    # Save workbook to response
    workbook.save(response)
    return response


def export_to_pdf(queryset):
    """
    Export transaction queryset to PDF format using ReportLab.
    
    Args:
        queryset: QuerySet of Transaction objects to export
        
    Returns:
        HttpResponse: PDF file as HTTP response with appropriate headers
    """
    # Create HTTP response with PDF content type
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename=transactions_report_{timezone.now().strftime("%Y%m%d_%H%M%S")}.pdf'
    
    # Create PDF document
    doc = SimpleDocTemplate(response, pagesize=A4)
    elements = []
    
    # Get sample styles for formatting
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1,  # Center alignment
        textColor=colors.darkblue
    )
    
    # Add title
    title = Paragraph("Transactions Report", title_style)
    elements.append(title)
    elements.append(Spacer(1, 12))
    
    # Add generation timestamp
    timestamp_text = f"Generated on: {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}"
    timestamp_para = Paragraph(timestamp_text, styles['Normal'])
    elements.append(timestamp_para)
    elements.append(Spacer(1, 12))
    
    # Prepare table data
    table_data = [
        ['ID', 'Type', 'Remark', 'Amount', 'Date', 'Created']  # Header row
    ]
    
    # Add transaction data to table
    for transaction in queryset:
        table_data.append([
            str(transaction.id),
            transaction.get_transaction_type_display(),
            transaction.remark[:30] + '...' if len(transaction.remark) > 30 else transaction.remark,
            f"₹{transaction.amount:,.2f}",
            transaction.timestamp.strftime('%Y-%m-%d'),
            transaction.created_at.strftime('%Y-%m-%d')
        ])
    
    # Create table with styling
    table = Table(table_data, colWidths=[0.5*inch, 0.8*inch, 2.5*inch, 1*inch, 1*inch, 1*inch])
    
    # Apply table styling
    table.setStyle(TableStyle([
        # Header row styling
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        
        # Data rows styling
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.beige, colors.white]),
        
        # Grid and borders
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    
    elements.append(table)
    
    # Add summary information
    elements.append(Spacer(1, 12))
    total_amount = sum(transaction.amount for transaction in queryset)
    summary_text = f"Total Transactions: {queryset.count()} | Total Amount: ₹{total_amount:,.2f}"
    summary_para = Paragraph(summary_text, styles['Normal'])
    elements.append(summary_para)
    
    # Build PDF document
    doc.build(elements)
    return response
