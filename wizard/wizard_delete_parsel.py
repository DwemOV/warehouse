from odoo import models, fields, _
from odoo.exceptions import ValidationError

class WizardDeleteParsel(models.TransientModel):
    _name = 'wizard.delete.parsel'
    _description = 'Parcel Deletion Confirmation'

    parsel_id = fields.Many2one('warehouse.parsel', string='Parcel', required=True)
    confirm = fields.Boolean(string='Confirm Deletion', required=True)

    def action_confirm_delete(self):
        self.ensure_one()
        if not self.confirm:
            raise ValidationError(_("You must confirm the deletion."))
        if self.parsel_id.active:
            raise ValidationError(_("Cannot delete an active parcel. Please archive it first."))
        self.parsel_id.unlink()
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'warehouse.parsel',
            'view_mode': 'list,form',
            'target': 'current',
            'tag': 'reload',
        }
