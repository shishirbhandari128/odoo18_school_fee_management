# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class FeePayment(models.Model):
    """Records each payment made by a student"""
    _name = 'school.fee.payment'
    _description = 'Fee Payment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'payment_date desc'

    # ─── Reference ──────────────────────────────────────────────────
    name = fields.Char(
        string='Receipt No.',
        readonly=True,
        default='New',
        copy=False
    )
    student_id = fields.Many2one(
        'school.student',
        string='Student',
        required=True,
        tracking=True
    )
    grade = fields.Selection(
        related='student_id.grade',
        string='Grade',
        store=True
    )

    # ─── Payment Details ─────────────────────────────────────────────
    payment_date = fields.Date(
        string='Payment Date',
        required=True,
        default=fields.Date.today,
        tracking=True
    )
    amount = fields.Float(string='Amount Paid (NPR)', required=True, tracking=True)
    payment_method = fields.Selection([
        ('cash', 'Cash'),
        ('bank_transfer', 'Bank Transfer'),
        ('cheque', 'Cheque'),
        ('esewa', 'eSewa'),
        ('khalti', 'Khalti'),
    ], string='Payment Method', default='cash', required=True)
    reference = fields.Char(string='Transaction Ref / Cheque No.')
    remarks = fields.Text(string='Remarks')

    # ─── Status ──────────────────────────────────────────────────────
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', tracking=True)

    # ─── Related fee info for receipt ────────────────────────────────
    fee_structure_id = fields.Many2one(
        related='student_id.fee_structure_id',
        string='Fee Structure',
        store=True
    )
    total_fee = fields.Float(
        related='student_id.total_fee',
        string='Total Fee',
        store=True
    )
    balance_after = fields.Float(
        string='Balance After Payment',
        compute='_compute_balance_after',
        store=True
    )

    received_by = fields.Many2one(
        'res.users',
        string='Received By',
        default=lambda self: self.env.user
    )

    # ─── Compute ─────────────────────────────────────────────────────
    @api.depends('student_id.balance_due', 'amount', 'state')
    def _compute_balance_after(self):
        for rec in self:
            if rec.state == 'confirmed':
                rec.balance_after = rec.student_id.balance_due
            else:
                rec.balance_after = 0.0

    # ─── Validation ──────────────────────────────────────────────────
    @api.constrains('amount')
    def _check_amount(self):
        for rec in self:
            if rec.amount <= 0:
                raise ValidationError("Payment amount must be greater than zero.")

    # ─── State Transitions ───────────────────────────────────────────
    def action_confirm(self):
        for rec in self:
            if rec.name == 'New':
                rec.name = self.env['ir.sequence'].next_by_code(
                    'school.fee.payment'
                ) or 'New'
            rec.state = 'confirmed'
            rec.message_post(
                body=f"Payment of NPR {rec.amount:,.0f} confirmed via {rec.payment_method}."
            )

    def action_cancel(self):
        for rec in self:
            rec.state = 'cancelled'

    def action_reset_draft(self):
        for rec in self:
            rec.state = 'draft'

    # ─── Auto-generate receipt number ────────────────────────────────
    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = 'New'  # will be assigned on confirm
        return super().create(vals)
