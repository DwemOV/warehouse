from odoo import models, fields, api, _


# =====================================
# зробив базовий клас для всіх регістрів, щось типу емуляціі 1с
# =====================================
class WarehouseRegisterBase(models.AbstractModel):
    _name = "warehouse.register.base"
    _description = "Base class for registers (automatic quantity sign)"

    def _get_default_quantity(self, vals):
        return 1

    @api.model
    def create(self, vals):

        if 'quantity' not in vals:
            vals['quantity'] = self._get_default_quantity(vals)


        if 'move_type' in vals and 'quantity' in vals:
            qty = vals.get('quantity', 0)
            if vals['move_type'] == 'minus':
                vals['quantity'] = -abs(qty)
            elif vals['move_type'] == 'plus':
                vals['quantity'] = abs(qty)

        return super().create(vals)

    def write(self, vals):
        res = super().write(vals)
        for rec in self:
            if rec.move_type == 'minus':
                rec.quantity = -abs(rec.quantity)
            elif rec.move_type == 'plus':
                rec.quantity = abs(rec.quantity)
        return res

# =====================================
# 1 Регістр "До отримання"
# =====================================
class WarehouseToReceive(models.Model):
    _name = "warehouse.to.receive"
    _description = "Register To Receive"
    _inherit = "warehouse.register.base"

    move_type = fields.Selection([
        ('plus', 'Awaiting Receipt (Plus)'),
        ('minus', 'Received (Minus)'),
    ], string="Movement Type", required=True, default='plus')

    date = fields.Datetime(string="Date", default=fields.Datetime.now)
    parsel_id = fields.Many2one(
        "warehouse.parsel",
        string="Parcel",
        required=True,
        ondelete="cascade")

    quantity = fields.Float(string="Quantity")

    def _get_default_quantity(self, vals):
        return 1

# =====================================
# 2 Регістр "До відправки"
# =====================================
class WarehouseToShip(models.Model):
    _name = "warehouse.to.ship"
    _description = "Register To Ship"
    _inherit = "warehouse.register.base"

    move_type = fields.Selection([
        ('plus', 'Awaiting Shipment (Plus)'),
        ('minus', 'Shipped (Minus)'),
    ], string="Movement Type", required=True, default='plus')

    date = fields.Datetime(string="Date", default=fields.Datetime.now)
    parsel_id = fields.Many2one("warehouse.parsel", string="Parcel", required=True, ondelete="cascade")
    quantity = fields.Float(string="Quantity")

    def _get_default_quantity(self, vals):
        return 1


# =====================================
# 3 Регістр "На складі"
# =====================================
class WarehouseInStock(models.Model):
    _name = "warehouse.in.stock"
    _description = "Register In Stock"
    _inherit = "warehouse.register.base"

    move_type = fields.Selection([
        ('plus', 'In Stock (Plus)'),
        ('minus', 'Shipped Out (Minus)'),
    ], string="Movement Type", required=True, default='plus')

    date = fields.Datetime(string="Date", default=fields.Datetime.now)
    parsel_id = fields.Many2one(
        "warehouse.parsel",
        string="Parcel",
        required=True,
        ondelete="cascade")
    warehouse_id = fields.Many2one("warehouse.carrier", string="Warehouse")
    zone = fields.Char(string="Zone")
    cell = fields.Char(string="Cell")
    quantity = fields.Float(string="Quantity", default=1)

    def _get_default_quantity(self, vals):
        return 1
