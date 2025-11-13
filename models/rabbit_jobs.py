from odoo import models
from odoo.addons.queue_job import job
import json
import logging

_logger = logging.getLogger(__name__)


class WarehouseRabbitJobs(models.AbstractModel):
    _name = 'warehouse.rabbit.jobs'
    _description = ('RabbitMQ Jobs for War'
                    'ehouse Managers')

    # vflgklf
    @job
    def process_manager_message(self, message_json):
        """
        Queue job — обробляє повідомлення RabbitMQ:
        створює або оновлює запис у warehouse.manager
        """
        try:
            data = json.loads(message_json)
            guid = data.get("GUID")
            code = data.get("ID")
            name = data.get("Name")
            fio = data.get("FIO")

            if not guid:
                _logger.warning("❌ Повідомлення без GUID — пропущено.")
                return

            Manager = self.env['warehouse.manager'].sudo()
            manager = Manager.search([('guid', '=', guid)], limit=1)

            vals = {
                'code': code,
                'name': name,
                'fio': fio,
                'active': True,
            }

            if manager:
                manager.write(vals)
                _logger.info(f"✅ Оновлено менеджера: {name} ({guid})")
            else:
                Manager.create(dict(vals, guid=guid))
                _logger.info(f"🆕 Створено нового менеджера: {name} ({guid})")

        except Exception as e:
            _logger.error(f"💥 Помилка при обробці повідомлення RabbitMQ: {e}")
