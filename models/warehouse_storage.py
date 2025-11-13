import logging

from odoo import models, fields

_logger = logging.getLogger(__name__)

class WarehouseStorage(models.Model):
    _name = "warehouse.storage"
    _description = "Warehouses"

    name = fields.Char()
