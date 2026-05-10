# -*- coding: utf-8 -*-
from odoo import models, fields, api


class SchoolStudent(models.Model):
    _name = 'school.student'
    _description = 'Student'
    _inherit = ['mail.thread', 'mail.activity.mixin']  # Enables chatter/logs

    # ─── Basic Info ────────────────────────────────────────────────
    name = fields.Char(string='Full Name', required=True, tracking=True, index=True)
    student_code = fields.Char(
        string='Student ID',
        readonly=True,
        default='New',
        copy=False,
        index=True
    )
    grade = fields.Selection([
        ('nursery', 'Nursery'),
        ('kg', 'Kindergarten'),
        ('1', 'Grade 1'), ('2', 'Grade 2'), ('3', 'Grade 3'),
        ('4', 'Grade 4'), ('5', 'Grade 5'), ('6', 'Grade 6'),
        ('7', 'Grade 7'), ('8', 'Grade 8'), ('9', 'Grade 9'),
        ('10', 'Grade 10'),
    ], string='Grade', required=True, tracking=True, index=True)

    date_of_birth = fields.Date(string='Date of Birth')
    gender = fields.Selection([
        ('male', 'Male'), ('female', 'Female'), ('other', 'Other')
    ], string='Gender')
    phone = fields.Char(string="Parent's Phone")
    email = fields.Char(string="Parent's Email")
    address = fields.Text(string='Address')
    active = fields.Boolean(default=True)
    enrollment_date = fields.Date(
        string='Enrollment Date',
        default=fields.Date.today
    )

    # ─── Fee Relations ──────────────────────────────────────────────
    fee_structure_id = fields.Many2one(
        'school.fee.structure',
        string='Fee Structure',
        tracking=True
    )
    payment_ids = fields.One2many(
        'school.fee.payment',
        'student_id',
        string='Payment History'
    )

    # ─── Computed Financial Fields ──────────────────────────────────
    total_fee = fields.Float(
        string='Total Fee',
        related='fee_structure_id.total_amount',
        store=True
    )
    amount_paid = fields.Float(
        string='Amount Paid',
        compute='_compute_amount_paid',
        store=True
    )
    balance_due = fields.Float(
        string='Balance Due',
        compute='_compute_balance_due',
        store=True
    )
    payment_status = fields.Selection([
        ('no_fee', 'No Fee Assigned'),
        ('unpaid', 'Unpaid'),
        ('partial', 'Partially Paid'),
        ('paid', 'Fully Paid'),
    ], string='Payment Status', compute='_compute_payment_status', store=True)

    # ─── Compute Methods ────────────────────────────────────────────
    @api.depends('payment_ids.amount', 'payment_ids.state')
    def _compute_amount_paid(self):
        for rec in self:
            rec.amount_paid = sum(
                p.amount for p in rec.payment_ids if p.state == 'confirmed'
            )

    @api.depends('total_fee', 'amount_paid')
    def _compute_balance_due(self):
        for rec in self:
            rec.balance_due = rec.total_fee - rec.amount_paid

    @api.depends('total_fee', 'amount_paid', 'fee_structure_id')
    def _compute_payment_status(self):
        for rec in self:
            if not rec.fee_structure_id:
                rec.payment_status = 'no_fee'
            elif rec.amount_paid <= 0:
                rec.payment_status = 'unpaid'
            elif rec.amount_paid < rec.total_fee:
                rec.payment_status = 'partial'
            else:
                rec.payment_status = 'paid'

    # ─── Auto-generate Student ID ────────────────────────────────────
    @api.model
    def create(self, vals):
        if vals.get('student_code', 'New') == 'New':
            vals['student_code'] = self.env['ir.sequence'].next_by_code(
                'school.student'
            ) or 'New'
        return super().create(vals)

    def name_get(self):
        return [(rec.id, f"[{rec.student_code}] {rec.name}") for rec in self]
