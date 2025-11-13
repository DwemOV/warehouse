import logging
import uuid

from odoo import fields, models, api

_logger = logging.getLogger(__name__)

class WarehouseProject(models.Model):
    _name = 'warehouse.project'
    _description = "Project"

    name = fields.Char(string="Name", required=True)
    days_to_expire = fields.Integer(string="Days to Expire")
    show_in_arm_reception = fields.Boolean(string="Show in ARM Reception")
    uuid_wms = fields.Char(
        string="UUID WMS",
        readonly=True,
        copy=False,
        default=lambda self: str(uuid.uuid4())
    )
