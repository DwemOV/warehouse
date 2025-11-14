import logging
import uuid
import json

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime

_logger = logging.getLogger(__name__)


class Parsel(models.Model):
    _name = "warehouse.parsel"
    _description = "Parcel"
    _inherit = ['mail.thread', 'mail.activity.mixin']

    to_receive_total = fields.Float(
        string="To Receive (Total Quantity)",
        compute="_compute_register_total",
        store=False
    )

    in_stock_total  = fields.Integer(
        string="In Stock",
        compute="_compute_register_total",
        store=False
    )

    to_ship_total  = fields.Integer(
        string="To Ship",
        compute="_compute_register_total",
        store=False
    )

    received_date = fields.Datetime(string='Received Date', tracking=True)

    comment = fields.Char(string='Comment', tracking=True)
    name = fields.Char(string='MeestChina Barcode', tracking=True)
    barcode_mmpo = fields.Char(string='MMPO Barcode', tracking=True)
    uuid_wms = fields.Char(
        string='UUID WMS',
        default=lambda self: str(uuid.uuid4()),
        readonly=True,
        tracking=True
    )
    active = fields.Boolean(string='Active', default=True, tracking=True)

    recipient_id = fields.Many2one('res.partner', string='Recipient', required=True, tracking=True)
    address = fields.Char(string='Delivery Address', readonly=False, tracking=True)
    carrier_id = fields.Many2one('warehouse.carrier', string='Carrier', tracking=True)
    project_id = fields.Many2one('warehouse.project', string='Project', tracking=True)

    create_date_formatted = fields.Datetime(
        string='Created',
        default=lambda self: datetime.now(),
        readonly=True,
        tracking=True
    )
    write_date_formatted = fields.Datetime(
        string='Updated',
        readonly=True,
        tracking=True
    )
    planned_arrival_date = fields.Date(string='Planned Arrival Date', tracking=True)
    received_date = fields.Datetime(string='Received Date', tracking=True)
    length = fields.Float(string='Length', digits=(6, 2), tracking=True)
    width = fields.Float(string='Width', digits=(6, 2), tracking=True)
    height = fields.Float(string='Height', digits=(6, 2), tracking=True)
    weight = fields.Float(string='Weight', digits=(6, 3), tracking=True)
    pieces = fields.Integer(string='Number of Pieces', tracking=True)
    paid = fields.Boolean(string='Paid', tracking=True)
    send_allowed = fields.Boolean(string='Allowed to Send', tracking=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('not_found', 'Not Found in WMS'),
        ('pending', 'Pending'),
        ('to_receive', 'To Receive'),
        ('in_stock', 'In Stock'),
        ('ready_to_ship', 'Ready to Ship'),
        ('cancelled', 'Cancelled'),
        ('delivered', 'Delivered'),
        ('disposed', 'Disposed'),
    ], string='Status', default='draft', tracking=True)

    change_log = fields.Html(
        string='Change History',
        compute='_compute_change_log',
        sanitize=False,
        store=True
    )

    to_receive_ids = fields.One2many(
        "warehouse.to.receive", "parsel_id", string="Register 'To Receive'", ondelete="cascade"
    )
    to_ship_ids = fields.One2many(
        "warehouse.to.ship", "parsel_id", string="Register 'To Ship'", ondelete="cascade"
    )
    in_stock_ids = fields.One2many(
        "warehouse.in.stock", "parsel_id", string="Register 'In Stock'", ondelete="cascade"
    )

    @api.onchange('recipient_id')
    def _onchange_recipient(self):
        if self.recipient_id:
            self.address = (self.recipient_id.contact_address or '')

    @api.model
    def create(self, vals):
        vals['write_date_formatted'] = datetime.now()
        if vals.get('recipient_id'):
            recipient = self.env['res.partner'].browse(vals['recipient_id'])
            vals['address'] = recipient.contact_address or ''
        vals['change_log'] = f"""
            <div style='margin-bottom:8px;padding:8px;border-left:3px solid #3498db;'>
                <strong>System</strong>
                <small style='color:gray;'>({fields.Datetime.now()})</small><br/>
                A new parcel was created.
            </div>
            """
        vals['comment']='Hello World2'
        return super(Parsel, self).create(vals)

    def write(self, vals):

        if self.env.context.get('install_mode') or self.env.context.get('test_mode'):
            return super().write(vals)

        if 'state' in vals:
            for rec in self:
                if rec.state in ('delivered', 'disposed', 'cancelled') and vals['state'] != rec.state:
                    raise ValidationError(_(
                        "You cannot change the status of a parcel that is already %s."
                    ) % rec.state.capitalize())
        if not self.comment:
            vals['comment']='Hello World write'

        vals['write_date_formatted'] = datetime.now()
        if vals.get('recipient_id'):
            recipient = self.env['res.partner'].browse(vals['recipient_id'])
            vals['address'] = recipient.contact_address or ''
        res = super(Parsel, self).write(vals)
        if not self.env.context.get('skip_change_log'):
            for rec in self:
                html = rec._generate_change_log_html()
                rec.with_context(skip_change_log=True).sudo().write({'change_log': html})

        self.env["rabbit.producer"].send_message("parsel", rec.to_json())

        return res

    def _generate_change_log_html(self):
        self.ensure_one()
        self.env.cr.flush()
        html = ""
        messages = self.env['mail.message'].search([
            ('model', '=', 'warehouse.parsel'),
            ('res_id', '=', self.id),
            ('tracking_value_ids', '!=', False)
        ], order='date desc')

        for msg in messages:
            author = msg.author_id.display_name or 'System'
            time_str = fields.Datetime.to_string(msg.date)
            html += f"""
                   <div style='margin-bottom:8px;padding:8px;border-left:3px solid #3498db;'>
                       <strong>{author}</strong>
                       <small style='color:gray;'>({time_str})</small><br/>
               """
            for tr in msg.tracking_value_ids:
                field_label = tr.field_id.field_description
                old_val = (tr.old_value_char
                           or tr.old_value_datetime
                           or tr.old_value_float
                           or tr.old_value_integer)
                new_val = (tr.new_value_char
                           or tr.new_value_datetime
                           or tr.new_value_float
                           or tr.new_value_integer)
                if tr.field_id.ttype in ['date', 'datetime']:
                    old_val = (tr.old_value_datetime and fields.Datetime.to_string(tr.old_value_datetime) or '—')
                    new_val = tr.new_value_datetime and fields.Datetime.to_string(tr.new_value_datetime) or '—'
                elif tr.field_id.ttype in ['float', 'integer', 'monetary']:
                    old_val = old_val if old_val is not None else '—'
                    new_val = new_val if new_val is not None else '—'
                elif tr.field_id.ttype == 'boolean':
                    old_val = '✅ Yes' if tr.old_value_integer == 1 else '❌ No'
                    new_val = '✅ Yes' if tr.new_value_integer == 1 else '❌ No'
                else:
                    old_val = old_val or '—'
                    new_val = new_val or '—'

                html += f"""
                       <span style='margin-left:8px;'>
                           <i style='color:gray;'>{field_label}</i>: {old_val} ➜ <b>{new_val}</b>
                       </span><br/>
                   """
            html += "</div>"

        return html

    def _compute_change_log(self):
        for rec in self:
            rec.change_log = rec._generate_change_log_html()

    def action_archive(self):
        for rec in self:
            if rec.active is False:
                raise UserError(_("Parcel '%s' is already archived.", rec.name or rec.id))
            rec.active = False
            rec.message_post(body=f"Parcel archived ({fields.Datetime.now()})")

    def action_unarchive(self):
        for rec in self:
            if rec.active:
                raise UserError(_("Parcel '%s' is not archived.", rec.name or rec.id))

        rec.active = True
        rec.message_post(body=f"Parcel restored from archive ({fields.Datetime.now()})")

    def unlink(self):
        for rec in self:
            if rec.active:
                raise ValidationError(
                    _("Cannot delete parcel '%s' because it is not archived!", rec.name or rec.id))
        return super().unlink()

    def action_open_delete_wizard(self):
        for rec in self:
            if rec.active:
                raise ValidationError(_("Cannot delete an active parcel. Please archive it first."))
            return {
                'type': 'ir.actions.act_window',
                'name': _('Delete Confirmation'),
                'res_model': 'wizard.delete.parsel',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_parsel_id': rec.id},
            }


    def action_open_to_receive(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'To Receive',
            'res_model': 'warehouse.to.receive',
            'view_mode': 'list,form',
            'domain': [('parsel_id', '=', self.id)],
            'context': {'default_parsel_id': self.id},
            'target': 'current',
        }

    def action_open_in_stock(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'In Stock',
            'res_model': 'warehouse.in.stock',
            'view_mode': 'list,form',
            'domain': [('parsel_id', '=', self.id)],
            'context': {'default_parsel_id': self.id},
            'target': 'current',
        }

    def action_open_to_ship(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'To Ship',
            'res_model': 'warehouse.to.ship',
            'view_mode': 'list,form',
            'domain': [('parsel_id', '=', self.id)],
            'context': {'default_parsel_id': self.id},
            'target': 'current',
        }

    @api.onchange('state')
    def _onchange_state_create_register(self):
        for rec in self:
            rec_id = rec.id or rec._origin.id
            if not rec_id:
                continue

            if rec.state == 'pending':
                self.env['warehouse.to.receive'].create({
                    'parsel_id': rec_id,
                    'move_type': 'plus',
                })

            elif rec.state == 'in_stock':
                self.env['warehouse.to.receive'].create({
                    'parsel_id': rec_id,
                    'move_type': 'minus',
                })
                self.env['warehouse.in.stock'].create({
                    'parsel_id': rec_id,
                    'move_type': 'plus',
                })

            elif rec.state == 'ready_to_ship':
                self.env['warehouse.to.ship'].create({
                    'parsel_id': rec_id,
                    'move_type': 'plus',
                })

            elif rec.state == 'delivered':
                self.env['warehouse.to.ship'].create({
                    'parsel_id': rec_id,
                    'move_type': 'minus',
                })
                self.env['warehouse.in.stock'].create({
                    'parsel_id': rec_id,
                    'move_type': 'minus',
                })

            elif rec.state == 'disposed':
                self.env['warehouse.in.stock'].create({
                    'parsel_id': rec_id,
                    'move_type': 'minus',
                })

    @api.depends('to_receive_ids', 'in_stock_ids', 'to_ship_ids')
    def _compute_register_total(self):
        for rec in self:
            rec.to_receive_total = sum(x['quantity'] for x in self.env['warehouse.to.receive'].search_read(
                [('parsel_id', '=', rec.id)], ['quantity']
            ))
            rec.in_stock_total  = sum(x['quantity'] for x in self.env['warehouse.in.stock'].search_read(
                [('parsel_id', '=', rec.id)], ['quantity']
            ))
            rec.to_ship_total  = sum(x['quantity'] for x in self.env['warehouse.to.ship'].search_read(
                [('parsel_id', '=', rec.id)], ['quantity']
            ))

    def to_json(self):
        """Return JSON string with all fields of the record."""
        self.ensure_one()

        data = {}

        for field_name, field in self._fields.items():
            value = self[field_name]

            # Many2one → {id, name}
            if field.type == 'many2one':
                data[field_name] = {
                    "id": value.id,
                    "name": value.name if value else False,
                }

            # One2many / Many2many → [ids]
            elif field.type in ('one2many', 'many2many'):
                data[field_name] = value.ids

            # Binary → skip or encode
            elif field.type == 'binary':
                data[field_name] = False  # можна замінити на base64

            # Інші типи
            else:
                data[field_name] = value

        # Повертаємо JSON-строку
        return json.dumps(data, ensure_ascii=False, default=str)
