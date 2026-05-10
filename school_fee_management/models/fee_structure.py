# -*- coding: utf-8 -*-
from odoo import models, fields, api


class FeeStructureLine(models.Model):
    """Individual fee line items (e.g. Tuition, Transport, Exam)"""
    _name = 'school.fee.structure.line'
    _description = 'Fee Structure Line'

    name = fields.Char(string='Fee Type', required=True)
    amount = fields.Float(string='Amount (NPR)', required=True)
    structure_id = fields.Many2one(
        'school.fee.structure',
        string='Fee Structure',
        ondelete='cascade'
    )
    description = fields.Char(string='Notes')


class FeeStructure(models.Model):
    """Fee template assigned to a grade/class"""
    _name = 'school.fee.structure'
    _description = 'Fee Structure'

    name = fields.Char(string='Structure Name', required=True)
    # e.g. "Grade 10 - 2024/25"
    grade = fields.Selection([
        ('nursery', 'Nursery'), ('kg', 'Kindergarten'),
        ('1', 'Grade 1'), ('2', 'Grade 2'), ('3', 'Grade 3'),
        ('4', 'Grade 4'), ('5', 'Grade 5'), ('6', 'Grade 6'),
        ('7', 'Grade 7'), ('8', 'Grade 8'), ('9', 'Grade 9'),
        ('10', 'Grade 10'),
    ], string='Applicable Grade')
    academic_year = fields.Char(string='Academic Year', default='2024/25')
    line_ids = fields.One2many(
        'school.fee.structure.line',
        'structure_id',
        string='Fee Items'
    )
    total_amount = fields.Float(
        string='Total Amount',
        compute='_compute_total',
        store=True
    )
    notes = fields.Text(string='Notes')
    active = fields.Boolean(default=True)

    @api.depends('line_ids.amount')
    def _compute_total(self):
        for rec in self:
            rec.total_amount = sum(rec.line_ids.mapped('amount'))

    def name_get(self):
        return [(r.id, f"{r.name} (NPR {r.total_amount:,.0f})") for r in self]
