# -*- coding: utf-8 -*-
{
    'name': 'School Fee Management',
    'version': '18.0.1.0.0',
    'category': 'Education',
    'summary': 'Manage student fees, payments, and generate receipts',
    'description': """
        School Fee Management Module
        =============================
        Features:
        - Define fee structures per grade/class
        - Assign fees to students
        - Record and track payments
        - Track outstanding balances (computed field)
        - Generate printable PDF fee receipts
        - Payment status: Draft → Partial → Paid → Overdue
        - Role-based access: Accountant vs Teacher
    """,
    'author': 'Shishir Bhandari',
    'depends': ['base', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'data/fee_sequence.xml',
        'views/student_views.xml',
        'views/fee_structure_views.xml',
        'views/fee_payment_views.xml',
        'views/menu.xml',
        'report/fee_receipt_report.xml',
        'report/fee_receipt_template.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
