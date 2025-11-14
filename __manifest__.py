# Copyright 2025 Sorokotiaha Oleh
# License OPL-1

{
    "name": "Warehouse",
    "summary": "test task Composition",
    "version": "18.0.1.0.1",
    "development_status": "Beta",
    "category": "Extra Tools",
    "author": "Sorokotiaha",
    "license": "OPL-1",
    "application": True,
    "installable": True,
    "depends": ["base", "base_setup", "mail", "contacts", "warehouse_rabbit"],
    "data": [
        'security/ir.model.access.csv',
        'views/warehouse_parsel.xml',
        'views/warehouse_storage.xml',
        'views/warehouse_carrier.xml',
        'views/warehouse_project.xml',
        'views/warehouse_action.xml',
        'views/res_config_settings_views.xml',
        'views/wizard_delete_parsel.xml',
        'views/warehouse_register_views.xml',
        'views/warehouse_manager.xml',
        'views/warehouse_menu.xml',
        'data/warehouse_carrier_demo.xml',
        'data/warehouse_project_demo.xml',
        'data/warehouse_storage_demo.xml',
        'data/warehouse_parsel_demo.xml',
    ],
    "assets": {
        "web.assets_backend": [
            "/warehouse/static/src/scss/change_log.scss",
            "/warehouse/static/src/css/menu_separator.css",
        ],
    },
}
