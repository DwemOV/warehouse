import logging

from odoo import models, fields

_logger = logging.getLogger(__name__)

class Carrier(models.Model):
    _name = "warehouse.carrier"
    _description = "Carrier"

    name = fields.Char()
