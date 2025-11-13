from odoo import models, fields

class WarehouseManager(models.Model):
    _name = 'warehouse.manager'
    _description = 'Warehouse Manager'

    guid = fields.Char(string="GUID", required=True)
    code = fields.Char(string="Employee ID", required=True)
    name = fields.Char(string="Name", required=True)
    fio = fields.Char(string="Full Name")

    active = fields.Boolean(string="Active", default=True)

    _sql_constraints = [
        ('guid_unique', 'unique(guid)', 'GUID must be unique!'),
    ]
